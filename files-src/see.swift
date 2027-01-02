// The app's eyes: a small program that finds people, faces and things in pictures and videos, and the beat in music.
// Built with:  swiftc -O -parse-as-library -target arm64-apple-macos26.0 see.swift -o see
//
//   see look FILE …              one line of JSON for each picture or video: how good it looks, its faces, what to keep in view
//   see cut person|subject IN OUT   a grey picture or video that is white where the person or thing is
//   see beats IN.wav             the speed of the music and the second of each beat, as JSON
// Progress comes as lines `part 0.400 words`. Vision is Apple's own. It runs on the Neural Engine, so it leaves the
// processor and the graphics chip to the rest of the app, and nothing leaves this Mac.
import Accelerate
import AVFoundation
import CoreImage
import Foundation
import ImageIO
import UniformTypeIdentifiers
import Vision

struct Trouble: Error { let why: String }
func say(_ line: String) { print(line); fflush(stdout) }
func part(_ x: Double, _ text: String) { say(String(format: "part %.3f ", min(max(x, 0), 0.999)) + text) }
func round3(_ x: Double) -> Double { (x * 1000).rounded() / 1000 }
func json(_ x: Any) -> String { String(data: (try? JSONSerialization.data(withJSONObject: x, options: [.sortedKeys, .withoutEscapingSlashes])) ?? Data(), encoding: .utf8) ?? "{}" }
func isVideo(_ path: String) -> Bool { ["mp4", "mov", "m4v"].contains((path as NSString).pathExtension.lowercased()) }

@main struct See {
    static func main() async {
        setvbuf(stdout, nil, _IOLBF, 0)
        let a = Array(CommandLine.arguments.dropFirst())
        do {
            switch (a.first ?? "", a.count) {
            case ("look", 2...): for p in a.dropFirst() { do { say(json(try await look(p))) } catch { say(json(["path": p, "bad": true])) } }
            case ("cut", 4): try await cut(a[1], a[2], a[3])
            case ("beats", 2): say(json(try beats(a[1])))
            default: throw Trouble(why: "usage: see look FILE … | cut person|subject IN OUT | beats IN.wav")
            }
        } catch let e as Trouble { say(e.why); exit(1) } catch { say("\(error.localizedDescription)"); exit(1) }
    }

    // MARK: look

    static func picture(_ path: String, _ longest: Int = 0) throws -> CGImage {
        guard let src = CGImageSourceCreateWithURL(URL(fileURLWithPath: path) as CFURL, nil) else { throw Trouble(why: "\(path) can not be opened.") }
        var o: [CFString: Any] = [kCGImageSourceCreateThumbnailFromImageAlways: true, kCGImageSourceCreateThumbnailWithTransform: true]
        if longest > 0 { o[kCGImageSourceThumbnailMaxPixelSize] = longest }
        guard let img = CGImageSourceCreateThumbnailAtIndex(src, 0, o as CFDictionary) else { throw Trouble(why: "\(path) can not be opened.") }
        return img
    }
    /// The middle of the faces that matter, in parts of the picture from its top left corner, and the boxes of all.
    static func faces(_ found: [VNFaceObservation]) -> (CGPoint?, [[Double]]) {
        let all = found.filter { $0.confidence > 0.5 }.map { $0.boundingBox }.sorted { $0.width * $0.height > $1.width * $1.height }
        let boxes = all.prefix(12).map { [round3($0.minX), round3(1 - $0.maxY), round3($0.width), round3($0.height)] }
        guard let first = all.first else { return (nil, boxes) }
        // People in the background do not pull the picture away from the one in front.
        let near = all.filter { $0.width * $0.height > first.width * first.height * 0.4 }
        var u = near.reduce(first) { $0.union($1) }
        if u.width > 0.5 { u = first }
        return (CGPoint(x: u.midX, y: 1 - u.midY), boxes)
    }
    static func look(_ path: String) async throws -> [String: Any] {
        if isVideo(path) { return try await lookVideo(path) }
        let img = try picture(path, 1600)
        let (face, score, seen) = (VNDetectFaceRectanglesRequest(), VNCalculateImageAestheticsScoresRequest(), VNGenerateAttentionBasedSaliencyImageRequest())
        try VNImageRequestHandler(cgImage: img).perform([face, score, seen])
        var out: [String: Any] = ["path": path]
        let (mid, boxes) = faces(face.results ?? [])
        out["faces"] = boxes
        if let s = score.results?.first { out["score"] = round3(Double(s.overallScore)); out["paper"] = s.isUtility }
        if let m = mid { out["focus"] = [[0, round3(m.x), round3(m.y)]] }
        else if let b = seen.results?.first?.salientObjects?.first?.boundingBox { out["focus"] = [[0, round3(b.midX), round3(1 - b.midY)]] }
        return out
    }
    static func lookVideo(_ path: String) async throws -> [String: Any] {
        let asset = AVURLAsset(url: URL(fileURLWithPath: path))
        let long = try await asset.load(.duration).seconds
        let gen = AVAssetImageGenerator(asset: asset)
        gen.appliesPreferredTrackTransform = true
        gen.maximumSize = CGSize(width: 960, height: 960)
        // Five looks a second follow a person who walks. A long recording is looked at less often.
        let step = max(0.2, long / 1500)
        gen.requestedTimeToleranceBefore = CMTime(seconds: step / 2, preferredTimescale: 600)
        gen.requestedTimeToleranceAfter = gen.requestedTimeToleranceBefore
        var times: [CMTime] = []
        var t = 0.0
        while t < long { times.append(CMTime(seconds: t, preferredTimescale: 600)); t += step }
        var track: [(Double, CGPoint)] = []
        var (most, score, scored, n): ([[Double]], Double, Int, Int) = ([], 0, 0, 0)
        for await r in gen.images(for: times) {
            n += 1
            if n % 25 == 0 { part(Double(n) / Double(times.count), "Looking at the video") }
            guard let img = try? r.image else { continue }
            let face = VNDetectFaceRectanglesRequest()
            var all: [VNRequest] = [face]
            let good = VNCalculateImageAestheticsScoresRequest()
            if n % 10 == 1 { all.append(good) }
            try VNImageRequestHandler(cgImage: img).perform(all)
            if let s = good.results?.first { score += Double(s.overallScore); scored += 1 }
            let (mid, boxes) = faces(face.results ?? [])
            if boxes.count > most.count { most = boxes }
            if let m = mid { track.append((r.requestedTime.seconds, m)) }
        }
        var out: [String: Any] = ["path": path, "faces": most, "score": round3(score / Double(max(scored, 1))), "paper": false]
        // A face that is there for a moment only does not steer the picture.
        if Double(track.count) > Double(max(n, 1)) * 0.25 { out["focus"] = calm(track).map { [round3($0.0), round3($0.1.x), round3($0.1.y)] } }
        return out
    }
    /// A camera that follows someone stands still while they only nod, and swings slowly when they walk.
    static func calm(_ track: [(Double, CGPoint)]) -> [(Double, CGPoint)] {
        var mid: [(Double, CGPoint)] = []
        for i in track.indices {
            // The middle one of five looks drops a face that was seen in the wrong place once.
            let near = track[max(0, i - 2)...min(track.count - 1, i + 2)]
            let (xs, ys) = (near.map { $0.1.x }.sorted(), near.map { $0.1.y }.sorted())
            mid.append((track[i].0, CGPoint(x: xs[xs.count / 2], y: ys[ys.count / 2])))
        }
        var (at, goal) = (mid[0].1, mid[0].1)
        var out: [(Double, CGPoint)] = [(0, at)]
        for i in mid.indices.dropFirst() {
            let (t, p) = mid[i]
            let gap = t - mid[i - 1].0
            // A jump is a cut in the recording: the camera jumps with it.
            if abs(p.x - mid[i - 1].1.x) > 0.25 { out.append((t - 0.02, at)); at = p; goal = p; out.append((t, at)); continue }
            if abs(p.x - goal.x) > 0.05 || abs(p.y - goal.y) > 0.07 { goal = p }
            let k = 1 - exp(-gap / 0.5)
            at = CGPoint(x: at.x + (goal.x - at.x) * k, y: at.y + (goal.y - at.y) * k)
            if let l = out.last, abs(l.1.x - at.x) + abs(l.1.y - at.y) > 0.002 || i == mid.count - 1 {
                if t - l.0 > gap * 1.5 { out.append((t - gap, l.1)) }
                out.append((t, at))
            }
        }
        return out
    }

    // MARK: cut

    static let context = CIContext(options: [.cacheIntermediates: false])
    /// Lays the mask over the picture, and makes what is nearly black or white so. A mask with fewer dots than the
    /// picture follows the picture's own edges.
    static func sharp(_ mask: CVPixelBuffer, _ img: CIImage) -> CIImage {
        let small = CIImage(cvPixelBuffer: mask)
        var up = small.transformed(by: CGAffineTransform(scaleX: img.extent.width / small.extent.width, y: img.extent.height / small.extent.height), highQualityDownsample: true)
        if small.extent.width < img.extent.width, let f = CIFilter(name: "CIEdgePreserveUpsampleFilter", parameters: [kCIInputImageKey: img, "inputSmallImage": small, "inputSpatialSigma": 3.0, "inputLumaSigma": 0.15])?.outputImage { up = f.cropped(to: img.extent) }
        let k = CGFloat(1.18), b = CGFloat(-0.09)
        return up.applyingFilter("CIColorMatrix", parameters: ["inputRVector": CIVector(x: k, y: 0, z: 0, w: 0), "inputGVector": CIVector(x: k, y: 0, z: 0, w: 0), "inputBVector": CIVector(x: k, y: 0, z: 0, w: 0), "inputAVector": CIVector(x: 0, y: 0, z: 0, w: 0), "inputBiasVector": CIVector(x: b, y: b, z: b, w: 1)]).applyingFilter("CIColorClamp").cropped(to: img.extent)
    }
    static func cut(_ what: String, _ from: String, _ to: String) async throws {
        if isVideo(from) { try await cutVideo(what, from, to); return }
        let img = try picture(from, 4096)
        let ci = CIImage(cgImage: img)
        let h = VNImageRequestHandler(cgImage: img)
        var mask: CVPixelBuffer?
        if what == "person" {
            let r = VNGeneratePersonSegmentationRequest()
            r.qualityLevel = .accurate; r.outputPixelFormat = kCVPixelFormatType_OneComponent8
            try h.perform([r]); mask = r.results?.first?.pixelBuffer
        } else {
            let r = VNGenerateForegroundInstanceMaskRequest()
            try h.perform([r])
            if let o = r.results?.first { mask = try o.generateScaledMaskForImage(forInstances: o.allInstances, from: h) }
        }
        guard let m = mask, covers(m) else { throw Trouble(why: what == "person" ? "No person was found in this picture." : "Nothing stands out from the background in this picture.") }
        // The mask of a thing has the size of the picture already.
        let out = what == "subject" ? CIImage(cvPixelBuffer: m) : sharp(m, ci)
        guard let g = context.createCGImage(out, from: ci.extent, format: .RGBA8, colorSpace: CGColorSpace(name: CGColorSpace.sRGB)!), let d = CGImageDestinationCreateWithURL(URL(fileURLWithPath: to) as CFURL, UTType.png.identifier as CFString, 1, nil) else { throw Trouble(why: "The cut-out could not be saved.") }
        CGImageDestinationAddImage(d, g, nil)
        if !CGImageDestinationFinalize(d) { throw Trouble(why: "The cut-out could not be saved.") }
    }
    /// Whether anything of the mask is white.
    static func covers(_ m: CVPixelBuffer) -> Bool {
        CVPixelBufferLockBaseAddress(m, .readOnly); defer { CVPixelBufferUnlockBaseAddress(m, .readOnly) }
        guard let p = CVPixelBufferGetBaseAddress(m) else { return false }
        let (w, h, row, float) = (CVPixelBufferGetWidth(m), CVPixelBufferGetHeight(m), CVPixelBufferGetBytesPerRow(m), CVPixelBufferGetPixelFormatType(m) == kCVPixelFormatType_OneComponent32Float)
        var (n, all) = (0, 0)
        for y in stride(from: 0, to: h, by: max(1, h / 90)) { for x in stride(from: 0, to: w, by: max(1, w / 90)) {
            all += 1
            if float ? (p + y * row).assumingMemoryBound(to: Float.self)[x] > 0.5 : (p + y * row).assumingMemoryBound(to: UInt8.self)[x] > 127 { n += 1 }
        } }
        return Double(n) > Double(all) * 0.004
    }
    static func cutVideo(_ what: String, _ from: String, _ to: String) async throws {
        let asset = AVURLAsset(url: URL(fileURLWithPath: from))
        guard let track = try await asset.loadTracks(withMediaType: .video).first else { throw Trouble(why: "This video has no picture.") }
        let (long, size, turn) = (try await asset.load(.duration).seconds, try await track.load(.naturalSize), try await track.load(.preferredTransform))
        let reader = try AVAssetReader(asset: asset)
        let src = AVAssetReaderTrackOutput(track: track, outputSettings: [kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_420YpCbCr8BiPlanarVideoRange])
        src.alwaysCopiesSampleData = false
        reader.add(src)
        // A soft edge needs no more than this, and it is half the work of 4K.
        let k = min(1, 1080 / min(size.width, size.height))
        let (w, h) = (Int(size.width * k / 2) * 2, Int(size.height * k / 2) * 2)
        let url = URL(fileURLWithPath: to)
        try? FileManager.default.removeItem(at: url)
        let writer = try AVAssetWriter(outputURL: url, fileType: .mp4)
        let sink = AVAssetWriterInput(mediaType: .video, outputSettings: [AVVideoCodecKey: AVVideoCodecType.h264, AVVideoWidthKey: w, AVVideoHeightKey: h, AVVideoCompressionPropertiesKey: [AVVideoAverageBitRateKey: w * h * 3, AVVideoMaxKeyFrameIntervalKey: 15, AVVideoAllowFrameReorderingKey: false]])
        sink.transform = turn
        sink.expectsMediaDataInRealTime = false
        let pool = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: sink, sourcePixelBufferAttributes: [kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA, kCVPixelBufferWidthKey as String: w, kCVPixelBufferHeightKey as String: h, kCVPixelBufferIOSurfacePropertiesKey as String: [:]])
        writer.add(sink)
        guard reader.startReading(), writer.startWriting() else { throw Trouble(why: "The video could not be read.") }
        writer.startSession(atSourceTime: .zero)
        // One request for the whole video: it knows the picture before, so the edge does not flicker.
        let person = VNGeneratePersonSegmentationRequest()
        person.qualityLevel = .accurate; person.outputPixelFormat = kCVPixelFormatType_OneComponent8
        let row = VNSequenceRequestHandler()
        var (n, found) = (0, 0)
        let way: CGImagePropertyOrientation = turn.b == 1 ? .right : turn.b == -1 ? .left : turn.a == -1 ? .down : .up
        while let s = src.copyNextSampleBuffer() {
            guard let px = CMSampleBufferGetImageBuffer(s) else { continue }
            let at = CMSampleBufferGetPresentationTimeStamp(s)
            try autoreleasepool {
                // Vision wants to see people upright; the mask lies as the stored picture does.
                var mask: CVPixelBuffer?
                if what == "person" { try row.perform([person], on: px, orientation: way); mask = person.results?.first?.pixelBuffer }
                else { let one = VNGenerateForegroundInstanceMaskRequest(); let hd = VNImageRequestHandler(cvPixelBuffer: px, orientation: way); try hd.perform([one]); if let o = one.results?.first { mask = try o.generateScaledMaskForImage(forInstances: o.allInstances, from: hd) } }
                var buf: CVPixelBuffer?
                CVPixelBufferPoolCreatePixelBuffer(nil, pool.pixelBufferPool!, &buf)
                guard let out = buf else { throw Trouble(why: "There is not enough memory to cut out this video.") }
                let whole = CGRect(x: 0, y: 0, width: w, height: h)
                var pic = CIImage(color: .black).cropped(to: whole)
                if let m = mask {
                    if n % 15 == 0 && covers(m) { found += 1 }
                    let stored = CIImage(cvPixelBuffer: px)
                    var up = CIImage(cvPixelBuffer: m)
                    if way != .up { up = up.oriented(way == .right ? .left : way == .left ? .right : .down); up = up.transformed(by: CGAffineTransform(translationX: -up.extent.minX, y: -up.extent.minY)) }
                    let small = stored.transformed(by: CGAffineTransform(scaleX: CGFloat(w) / stored.extent.width, y: CGFloat(h) / stored.extent.height)).cropped(to: whole)
                    if way == .up && what == "person" { pic = sharp(m, small) } else { pic = up.transformed(by: CGAffineTransform(scaleX: CGFloat(w) / up.extent.width, y: CGFloat(h) / up.extent.height)).applyingFilter("CIColorMatrix", parameters: ["inputGVector": CIVector(x: 1, y: 0, z: 0, w: 0), "inputBVector": CIVector(x: 1, y: 0, z: 0, w: 0)]).cropped(to: whole) }
                }
                context.render(pic, to: out, bounds: whole, colorSpace: CGColorSpace(name: CGColorSpace.itur_709)!)
                while !sink.isReadyForMoreMediaData { usleep(2000) }
                if !pool.append(out, withPresentationTime: at) { throw Trouble(why: "The cut-out could not be saved.") }
            }
            n += 1
            if n % 10 == 0 { part(at.seconds / max(long, 0.1), "Cutting out the \(what == "person" ? "person" : "thing in front")") }
        }
        sink.markAsFinished()
        await writer.finishWriting()
        if writer.status != .completed || reader.status == .failed { throw Trouble(why: "The cut-out could not be saved.") }
        if found == 0 { try? FileManager.default.removeItem(at: url); throw Trouble(why: what == "person" ? "No person was found in this video." : "Nothing stands out from the background in this video.") }
    }

    // MARK: beats

    /// Where the sound gets louder in many pitches at once, 86 times a second; then the steady row of beats that fits best.
    static func beats(_ path: String) throws -> [String: Any] {
        let file = try AVAudioFile(forReading: URL(fileURLWithPath: path))
        let rate = file.processingFormat.sampleRate
        guard let buf = AVAudioPCMBuffer(pcmFormat: file.processingFormat, frameCapacity: AVAudioFrameCount(file.length)) else { throw Trouble(why: "This sound is too long.") }
        try file.read(into: buf)
        let count = Int(buf.frameLength)
        guard count > Int(rate) * 2, let ch = buf.floatChannelData else { throw Trouble(why: "This sound is too short to have a beat.") }
        var x = [Float](repeating: 0, count: count)
        for c in 0..<Int(file.processingFormat.channelCount) { vDSP_vadd(x, 1, ch[c], 1, &x, 1, vDSP_Length(count)) }
        let (size, hop) = (2048, max(1, Int(rate / 86)))
        let fps = rate / Double(hop)
        let dft = try vDSP.DiscreteFourierTransform(count: size, direction: .forward, transformType: .complexComplex, ofType: Float.self)
        let window = vDSP.window(ofType: Float.self, usingSequence: .hanningDenormalized, count: size, isHalfWindow: false)
        let bands = 40
        var edges: [Int] = []
        for b in 0...bands { let f = 30.0 * pow(16000.0 / 30.0, Double(b) / Double(bands)); edges.append(min(size / 2 - 1, max(b + 1, Int(f / rate * Double(size))))) }
        var (flux, low, last): ([Double], [Double], [Double]) = ([], [], [])
        let zero = [Float](repeating: 0, count: size)
        var i = 0
        while i + size <= count {
            let (re, im) = dft.transform(real: vDSP.multiply(window, x[i..<i + size]), imaginary: zero)
            var now: [Double] = []
            for b in 0..<bands {
                var e: Float = 0
                for k in edges[b]...max(edges[b], edges[b + 1] - 1) { e += re[k] * re[k] + im[k] * im[k] }
                now.append(log1p(Double(e) * 4))
            }
            var (up, bass) = (0.0, 0.0)
            if !last.isEmpty { for b in 0..<bands { let d = max(0, now[b] - last[b]); up += d; if b < 12 { bass += d } } }
            flux.append(up); low.append(bass); last = now
            i += hop
        }
        // Loud and quiet passages count the same.
        let n = flux.count
        var on = [Double](repeating: 0, count: n)
        for j in 0..<n { let a = max(0, j - 43), b = min(n, j + 43); let near = flux[a..<b]; let m = near.reduce(0, +) / Double(b - a); on[j] = max(0, flux[j] - m) }
        let most = on.max() ?? 1
        guard most > 0.01 else { throw Trouble(why: "No beat was found in this sound.") }
        for j in 0..<n { on[j] /= most }
        var (best, gap) = (-1.0, 0.0)
        for bpm in stride(from: 60.0, through: 190.0, by: 0.5) {
            let lag = 60 / bpm * fps
            var sum = 0.0
            for m in 1...4 { let l = lag * Double(m); var s = 0.0; for j in 0..<max(0, n - Int(l) - 1) { let f = l - floor(l); s += on[j] * (on[j + Int(l)] * (1 - f) + on[j + Int(l) + 1] * f) }; sum += s / Double(max(1, n - Int(l))) / Double(m).squareRoot() }
            // People feel 120 a minute as the beat more readily than 60 or 190.
            let d = log2(bpm / 120) / 0.9
            let score = sum * exp(-0.5 * d * d)
            if score > best { best = score; gap = lag }
        }
        var (total, from) = (on, [Int](repeating: -1, count: n))
        for j in 0..<n {
            var (top, at) = (0.0, -1)
            for p in max(0, j - Int(gap * 2))..<max(0, j - Int(gap / 2)) { let d = log(Double(j - p) / gap); let s = total[p] - 40 * d * d * 0.6; if s > top || at < 0 { top = s; at = p } }
            if at >= 0 && top > 0 { total[j] += top; from[j] = at }
        }
        var j = (max(0, n - Int(gap * 1.5))..<n).max { total[$0] < total[$1] } ?? 0
        var row: [Int] = []
        while j >= 0 { row.append(j); j = from[j] }
        row.reverse()
        // The first beat of a bar has the most bass.
        var (bar, heavy) = (0, -1.0)
        for s in 0..<4 { var e = 0.0; for (k, r) in row.enumerated() where k % 4 == s { e += low[r] + on[r] }; if e > heavy { heavy = e; bar = s } }
        let offset = Double(size) / 2 / rate
        let at = row.map { round3(Double($0) / fps + offset) }
        return ["dur": round3(Double(count) / rate), "bpm": (60 * fps / gap * 10).rounded() / 10, "beats": at, "bars": at.enumerated().filter { $0.offset % 4 == bar }.map { $0.element }]
    }
}
