import AVFoundation
import AppKit

// usage: vidtool probe <file>
//        vidtool frame <file> <seconds> <out.jpg> <maxWidth>
let a = CommandLine.arguments
let url = URL(fileURLWithPath: a[2])
let asset = AVURLAsset(url: url)
let sem = DispatchSemaphore(value: 0)

if a[1] == "probe" {
    Task {
        let d = try await asset.load(.duration)
        let tracks = try await asset.loadTracks(withMediaType: .video)
        var s = "dur=\(String(format: "%.2f", d.seconds))"
        if let t = tracks.first {
            let sz = try await t.load(.naturalSize)
            let fps = try await t.load(.nominalFrameRate)
            let br = try await t.load(.estimatedDataRate)
            s += " size=\(Int(sz.width))x\(Int(sz.height)) fps=\(fps) kbps=\(Int(br/1000))"
        }
        let au = try await asset.loadTracks(withMediaType: .audio)
        s += " audio=\(au.count)"
        print(s); sem.signal()
    }
} else {
    let t = Double(a[3])!
    let out = URL(fileURLWithPath: a[4])
    let maxW = CGFloat(Double(a[5])!)
    let g = AVAssetImageGenerator(asset: asset)
    g.appliesPreferredTrackTransform = true
    g.requestedTimeToleranceBefore = .zero
    g.requestedTimeToleranceAfter = .zero
    g.maximumSize = CGSize(width: maxW, height: maxW)
    g.generateCGImageAsynchronously(for: CMTime(seconds: t, preferredTimescale: 600)) { img, _, err in
        if let img = img {
            let rep = NSBitmapImageRep(cgImage: img)
            let data = rep.representation(using: .jpeg, properties: [.compressionFactor: 0.82])!
            try! data.write(to: out)
            print("ok \(img.width)x\(img.height)")
        } else { print("err \(String(describing: err))") }
        sem.signal()
    }
}
sem.wait()
