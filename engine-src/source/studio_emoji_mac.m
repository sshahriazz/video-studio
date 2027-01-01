// Video Studio: one emoji as a colour picture. Text is drawn from outlines, which colour emoji do not have, so the
// film shows each emoji as an image instead. The PNG is kept in the user's temporary folder and used again.
// Compiled with: -std=c23 -fobjc-arc -Wall -Wextra -Werror

#import <CoreGraphics/CoreGraphics.h>
#import <CoreText/CoreText.h>
#import <Foundation/Foundation.h>
#import <ImageIO/ImageIO.h>
#include <string.h>
#include "err_shared.h"

#pragma GCC visibility push(hidden)

// Large enough to stay sharp in a 4K film, small enough that dozens of them cost little.
enum { SIDE = 320 };

// Writes the picture and its path. Returns the path's length, or 0 when the text has no colour picture.
BLOODSHOT_EXPORT uint64_t bloodshot_studio_emoji(const uint8_t *text, uint64_t text_len, uint8_t *out, uint64_t out_len) {
    if (!text || text_len == 0u || text_len > 128u || !out) return 0u;
    @autoreleasepool {
        NSString *s = [[NSString alloc] initWithBytes:text length:(NSUInteger)text_len encoding:NSUTF8StringEncoding];
        if (!s) return 0u;
        NSMutableString *name = [NSMutableString stringWithString:@"emoji"];
        for (uint64_t i = 0; i < text_len; i++) [name appendFormat:@"%02x", text[i]];
        NSString *dir = [NSTemporaryDirectory() stringByAppendingPathComponent:@"video-studio-emoji"];
        NSString *path = [[dir stringByAppendingPathComponent:name] stringByAppendingPathExtension:@"png"];
        const char *p = path.UTF8String;
        const size_t n = strlen(p);
        if (n > out_len) return 0u;
        if (![NSFileManager.defaultManager fileExistsAtPath:path]) {
            [NSFileManager.defaultManager createDirectoryAtPath:dir withIntermediateDirectories:YES attributes:nil error:nil];
            CTFontRef font = CTFontCreateWithName(CFSTR("AppleColorEmoji"), SIDE * 0.78, NULL);
            NSAttributedString *a = [[NSAttributedString alloc] initWithString:s attributes:@{(id)kCTFontAttributeName: (__bridge id)font}];
            CFRelease(font);
            CTLineRef line = CTLineCreateWithAttributedString((__bridge CFAttributedStringRef)a);
            CGColorSpaceRef cs = CGColorSpaceCreateWithName(kCGColorSpaceSRGB);
            CGContextRef c = CGBitmapContextCreate(NULL, SIDE, SIDE, 8, 0, cs, (CGBitmapInfo)kCGImageAlphaPremultipliedLast);
            CGColorSpaceRelease(cs);
            const CGRect ink = CTLineGetImageBounds(line, c);
            bool ok = c && ink.size.width > 0.0 && ink.size.height > 0.0;
            if (ok) {
                // An old font may show a joined emoji as several: shrink those to fit.
                const CGFloat k = fmin(1.0, SIDE / ink.size.width);
                CGContextScaleCTM(c, k, k);
                CGContextSetTextPosition(c, SIDE / k * 0.5 - CGRectGetMidX(ink), SIDE / k * 0.5 - CGRectGetMidY(ink));
                CTLineDraw(line, c);
                CGImageRef img = CGBitmapContextCreateImage(c);
                NSString *part = [path stringByAppendingFormat:@".%d", NSProcessInfo.processInfo.processIdentifier];
                CGImageDestinationRef d = CGImageDestinationCreateWithURL((__bridge CFURLRef)[NSURL fileURLWithPath:part], CFSTR("public.png"), 1, NULL);
                if (d) { CGImageDestinationAddImage(d, img, NULL); ok = CGImageDestinationFinalize(d); CFRelease(d); } else ok = false;
                CGImageRelease(img);
                ok = ok && rename(part.UTF8String, p) == 0;
            }
            CGContextRelease(c);
            CFRelease(line);
            if (!ok) return 0u;
        }
        memcpy(out, p, n);
        return (uint64_t)n;
    }
}
