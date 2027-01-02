// The app's ears: a small program that writes down what is said in a recording, and records the microphone. Built with:
//   swiftc -O -parse-as-library -target arm64-apple-macos26.0 listen.swift -o listen
//
//   listen langs                     the languages, one line each: `en-US ready` or `de-DE`
//   listen words LANG IN.wav OUT     writes the words and when each is said as JSON
//   listen record OUT.wav            records until it reads `stop` or its input closes
// Progress comes as lines `part 0.400 words`, as our other programs say it. While it records, every line is
// `level 0.42 3.25`: how loud it is now, 0 to 1, and the seconds so far. All of it is Apple's own and stays on this Mac.
//
// Two of Apple's recognisers listen together. One writes sentences with their signs and hears every "um", but is vague
// about when. The other knows to a few hundredths of a second where each word begins and ends, and leaves the "um" out.
// The words of the first get the times of the second, and what only the first heard goes in the gap where it must be.
import AVFoundation
import Foundation
import Speech

struct Word { var w: String; var s: Double; var e: Double }
struct Trouble: Error { let why: String }

func say(_ line: String) { print(line); fflush(stdout) }
func part(_ x: Double, _ text: String) { say(String(format: "part %.3f ", min(max(x, 0), 0.999)) + text) }

@main struct Listen {
    static func main() async {
        setvbuf(stdout, nil, _IOLBF, 0)
        let a = Array(CommandLine.arguments.dropFirst())
        do {
            switch (a.first ?? "", a.count) {
            case ("langs", 1): await langs()
            case ("words", 4): try await words(a[1], a[2], a[3])
            case ("record", 2): try await record(a[1])
            default: throw Trouble(why: "usage: listen langs | words LANG IN.wav OUT.json | record OUT.wav")
            }
        } catch let e as Trouble { say(e.why); exit(1) } catch { say("\(error.localizedDescription)"); exit(1) }
    }

    static func langs() async {
        let have = Set(await DictationTranscriber.installedLocales.map { $0.identifier(.bcp47) })
        for x in Set(await DictationTranscriber.supportedLocales.map { $0.identifier(.bcp47) }).sorted() { say(have.contains(x) ? "\(x) ready" : x) }
    }

    // MARK: words

    static func words(_ lang: String, _ from: String, _ to: String) async throws {
        // `mac` is the first language of this Mac that Apple's recogniser knows.
        var found = await known(lang)
        if lang == "mac" { for l in Locale.preferredLanguages + ["en-US"] { found = await known(l); if found != nil { break } } }
        guard let locale = found else { throw Trouble(why: "This Mac can not write down \(lang).") }
        let exact = DictationTranscriber(locale: locale, contentHints: [], transcriptionOptions: [.punctuation], reportingOptions: [], attributeOptions: [.audioTimeRange])
        // Fewer languages have this one.
        let other = SpeechTranscriber.isAvailable ? await SpeechTranscriber.supportedLocale(equivalentTo: locale) : nil
        let full = other.map { SpeechTranscriber(locale: $0, transcriptionOptions: [], reportingOptions: [], attributeOptions: [.audioTimeRange]) }
        var modules: [any SpeechModule] = [exact]
        if let f = full { modules.append(f) }
        // macOS keeps a few languages for an app and refuses one more. Those not needed now are given back; they come again when asked for.
        let need = Set([locale, other].compactMap { $0?.identifier(.bcp47) })
        for old in await AssetInventory.reservedLocales where !need.contains(old.identifier(.bcp47)) {
            if await AssetInventory.reservedLocales.count + need.count <= AssetInventory.maximumReservedLocales { break }
            _ = await AssetInventory.release(reservedLocale: old)
        }
        if let job = try await AssetInventory.assetInstallationRequest(supporting: modules) {
            let eye = Task { while true { try await Task.sleep(for: .milliseconds(700)); part(job.progress.fractionCompleted * 0.3, "Getting this language from Apple, once") } }
            defer { eye.cancel() }
            do { try await job.downloadAndInstall() } catch { throw Trouble(why: "The language could not be downloaded from Apple. Check the internet connection, then try again.") }
        }
        let file = try AVAudioFile(forReading: URL(fileURLWithPath: from))
        let long = Double(file.length) / file.processingFormat.sampleRate
        part(0.3, "Listening")
        let analyzer = SpeechAnalyzer(modules: modules)
        async let timed: [Word] = {
            var out: [Word] = []
            for try await r in exact.results { out += runs(r.text); part(0.3 + 0.65 * (out.last?.e ?? 0) / max(long, 0.1), "Listening") }
            return out
        }()
        async let written: [Word] = {
            guard let f = full else { return [] }
            var out: [Word] = []
            for try await r in f.results { out += runs(r.text) }
            return out
        }()
        if let end = try await analyzer.analyzeSequence(from: file) { try await analyzer.finalizeAndFinish(through: end) } else { await analyzer.cancelAndFinishNow() }
        let all = trim(merge(tidy(try await written), tidy(try await timed), long), try loudness(from))
        let json: [String: Any] = ["lang": locale.identifier(.bcp47), "dur": round3(long), "words": all.map { ["w": $0.w, "s": round3($0.s), "e": round3($0.e)] as [String: Any] }]
        try JSONSerialization.data(withJSONObject: json, options: [.sortedKeys]).write(to: URL(fileURLWithPath: to), options: .atomic)
        part(1, "Wrote down \(all.count) words")
    }
    /// The language as the recogniser calls it. Another country's kind of it will do: `en-BD` is `en-US`.
    static func known(_ lang: String) async -> Locale? {
        let asked = Locale(identifier: lang)
        if let l = await DictationTranscriber.supportedLocale(equivalentTo: asked) { return l }
        let code = asked.language.languageCode?.identifier
        let like = await DictationTranscriber.supportedLocales.filter { $0.language.languageCode?.identifier == code }
        return like.first { $0.identifier(.bcp47) == "en-US" } ?? like.sorted { $0.identifier < $1.identifier }.first
    }
    static func round3(_ x: Double) -> NSDecimalNumber { NSDecimalNumber(string: String(format: "%.3f", x)) }

    static func runs(_ text: AttributedString) -> [Word] {
        var out: [Word] = []
        for run in text.runs {
            let w = String(text[run.range].characters)
            if let r = run.audioTimeRange { out.append(Word(w: w, s: r.start.seconds, e: r.end.seconds)) } else if !out.isEmpty { out[out.count - 1].w += w }
        }
        return out
    }
    /// One word each: signs on their own go to the word before, and a run of several words is shared out by letters.
    static func tidy(_ all: [Word]) -> [Word] {
        var out: [Word] = []
        for x in all {
            let ws = x.w.split(whereSeparator: \.isWhitespace).map(String.init)
            let letters = Double(ws.reduce(0) { $0 + $1.count })
            var at = x.s
            for w in ws {
                let to = at + (x.e - x.s) * Double(w.count) / max(letters, 1)
                if key(w).isEmpty { if !out.isEmpty { out[out.count - 1].w += w } } else { out.append(Word(w: w, s: at, e: to)) }
                at = to
            }
        }
        return out
    }
    static func key(_ w: String) -> String { String(String.UnicodeScalarView(w.lowercased().unicodeScalars.filter { CharacterSet.alphanumerics.contains($0) || CharacterSet.nonBaseCharacters.contains($0) })) }

    /// Decibels of every hundredth of a second, with the low hum turned down.
    static func loudness(_ path: String) throws -> [Float] {
        let f = try AVAudioFile(forReading: URL(fileURLWithPath: path), commonFormat: .pcmFormatFloat32, interleaved: false)
        let step = Int(f.processingFormat.sampleRate / 100)
        guard let b = AVAudioPCMBuffer(pcmFormat: f.processingFormat, frameCapacity: AVAudioFrameCount(step * 1000)) else { return [] }
        var raw: [Float] = [], last: Float = 0
        while f.framePosition < f.length {
            try f.read(into: b)
            let n = Int(b.frameLength)
            if n == 0 { break }
            let x = b.floatChannelData![0]
            var i = 0
            while i < n { var sum: Float = 0; let to = min(i + step, n); for k in i..<to { let d = x[k] - 0.9 * last; last = x[k]; sum += d * d }; raw.append(10 * log10(sum / Float(to - i) + 1e-9)); i = to }
        }
        return raw.indices.map { (raw[max($0 - 1, 0)] + 2 * raw[$0] + raw[min($0 + 1, raw.count - 1)]) / 4 }
    }
    /// The recogniser shares the quiet between two words among both. Each word gives back what is quiet at its ends.
    static func trim(_ all: [Word], _ e: [Float]) -> [Word] {
        if e.isEmpty { return all }
        return all.map { x in
            let a = min(Int(x.s * 100), e.count - 1), b = min(Int(x.e * 100), e.count - 1), mid = (a + b) / 2
            let near = e[max(mid - 150, 0)..<min(mid + 150, e.count)].sorted()
            let low = near[Int(Double(near.count) * 0.08)], high = near[min(Int(Double(near.count) * 0.9), near.count - 1)]
            let quiet = low + (high - low) * 0.4
            var c = a, g = b
            while c < b - 6 && e[c] < quiet { c += 1 }
            while g > c + 6 && e[g] < quiet { g -= 1 }
            return Word(w: x.w, s: c > a ? Double(c) / 100 : x.s, e: g < b ? Double(g) / 100 : x.e)
        }
    }
    /// The sentences of `text` with the times of `time`.
    static func merge(_ text: [Word], _ time: [Word], _ long: Double) -> [Word] {
        if text.isEmpty { return time }
        if time.isEmpty { return text }
        let a = text.map { key($0.w) }, b = time.map { key($0.w) }
        var twin = [Int?](repeating: nil, count: a.count)
        // What both heard alike, in order. Recordings can be an hour long, so only words near each other in time are compared.
        var at = 0
        var pairs: [(Int, Int)] = []
        let n = a.count, m = b.count, wide = 60
        var best = [[Int32]](repeating: [Int32](repeating: 0, count: 2 * wide + 2), count: n + 1)
        var mid = [Int](repeating: 0, count: n + 1)
        for i in 0..<n { while at < m - 1 && time[at].e < text[i].e { at += 1 }; mid[i] = at }
        mid[n] = m
        func get(_ i: Int, _ j: Int) -> Int32 { let k = j - mid[i] + wide; return i >= n || j >= m || k > 2 * wide ? 0 : (k < 0 ? 0 : best[i][k]) }
        for i in stride(from: n - 1, through: 0, by: -1) {
            for j in stride(from: min(mid[i] + wide, m - 1), through: max(mid[i] - wide, 0), by: -1) {
                var v = max(get(i + 1, j), get(i, j + 1))
                if a[i] == b[j] { v = max(v, get(i + 1, j + 1) + 1) }
                best[i][j - mid[i] + wide] = v
            }
        }
        var i = 0, j = 0
        while i < n && j < m {
            if a[i] == b[j] && get(i, j) == get(i + 1, j + 1) + 1 { pairs.append((i, j)); i += 1; j += 1 } else if get(i + 1, j) >= get(i, j + 1) { i += 1 } else { j += 1 }
        }
        for (i, j) in pairs { twin[i] = j }
        var out: [Word] = []
        i = 0; j = 0
        while i < n {
            if let t = twin[i] { out.append(Word(w: text[i].w, s: time[t].s, e: time[t].e)); i += 1; j = t + 1; continue }
            var to = i
            while to < n && twin[to] == nil { to += 1 }
            let end = to < n ? twin[to]! : m
            let heard = Array(time[j..<max(end, j)]), mine = Array(text[i..<to])
            if heard.count == mine.count { for k in 0..<mine.count { out.append(Word(w: mine[k].w, s: heard[k].s, e: heard[k].e)) } }
            else {
                // Written as one word and heard as two, or only one of them heard it.
                let from = heard.first?.s ?? out.last?.e ?? 0
                let last = heard.last?.e ?? (to < n ? time[end].s : min(max(mine.last!.e, from + 0.2), long))
                let letters = Double(mine.reduce(0) { $0 + $1.w.count })
                var t = from
                for x in mine { let l = (last - from) * Double(x.w.count) / max(letters, 1); out.append(Word(w: x.w, s: t, e: t + l)); t += l }
            }
            i = to; j = end
        }
        return out
    }

    // MARK: the microphone

    static func record(_ to: String) async throws {
        guard AVCaptureDevice.default(for: .audio) != nil else { throw Trouble(why: "This Mac has no microphone. Connect one, then try again.") }
        guard await AVCaptureDevice.requestAccess(for: .audio) else { say("denied"); exit(3) }
        let engine = AVAudioEngine()
        let from = engine.inputNode.outputFormat(forBus: 0)
        guard from.sampleRate > 0, from.channelCount > 0, let one = AVAudioFormat(commonFormat: .pcmFormatFloat32, sampleRate: 48000, channels: 1, interleaved: false), let way = AVAudioConverter(from: from, to: one) else { throw Trouble(why: "The microphone gives no sound. Choose another one in System Settings, Sound.") }
        let file = try AVAudioFile(forWriting: URL(fileURLWithPath: to), settings: [AVFormatIDKey: kAudioFormatLinearPCM, AVSampleRateKey: 48000, AVNumberOfChannelsKey: 1, AVLinearPCMBitDepthKey: 24, AVLinearPCMIsFloatKey: false], commonFormat: .pcmFormatFloat32, interleaved: false)
        let line = DispatchQueue(label: "file")
        var frames: Int64 = 0
        engine.inputNode.installTap(onBus: 0, bufferSize: 2400, format: from) { b, _ in
            guard let out = AVAudioPCMBuffer(pcmFormat: one, frameCapacity: AVAudioFrameCount(Double(b.frameLength) * 48000 / from.sampleRate) + 64) else { return }
            var given = false
            way.convert(to: out, error: nil) { _, s in if given { s.pointee = .noDataNow; return nil }; given = true; s.pointee = .haveData; return b }
            line.sync {
                try? file.write(from: out)
                frames += Int64(out.frameLength)
                var top: Float = 0
                let x = out.floatChannelData![0]
                for i in 0..<Int(out.frameLength) { top = max(top, abs(x[i])) }
                // 0 at -50 dB, 1 at full.
                say(String(format: "level %.2f %.2f", max(0, min(1, (20 * log10(top + 1e-6) + 50) / 50)), Double(frames) / 48000))
            }
        }
        try engine.start()
        say("on")
        while let l = readLine() { if l == "stop" { break } }
        engine.inputNode.removeTap(onBus: 0)
        engine.stop()
        line.sync {}
        say("end")
    }
}
