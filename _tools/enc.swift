import AVFoundation

// usage: enc <in> <out.mp4> <start> <duration|0> <width> <kbps> <audio 0/1> [fps]
let a = CommandLine.arguments
let src = AVURLAsset(url: URL(fileURLWithPath: a[1]))
let outURL = URL(fileURLWithPath: a[2])
let start = Double(a[3])!, durArg = Double(a[4])!
let W = Int(a[5])!, kbps = Int(a[6])!, wantAudio = a[7] == "1"
let fpsCap = a.count > 8 ? Double(a[8])! : 0
try? FileManager.default.removeItem(at: outURL)

let sem = DispatchSemaphore(value: 0)
Task {
  do {
    let total = try await src.load(.duration).seconds
    let dur = durArg > 0 ? min(durArg, total - start) : total - start
    let range = CMTimeRange(start: CMTime(seconds: start, preferredTimescale: 600), duration: CMTime(seconds: dur, preferredTimescale: 600))
    let vt = try await src.loadTracks(withMediaType: .video).first!
    let nat = try await vt.load(.naturalSize)
    let srcFps = Double(try await vt.load(.nominalFrameRate))
    let H = Int((Double(W) * Double(nat.height) / Double(nat.width) / 2).rounded()) * 2
    let reader = try AVAssetReader(asset: src); reader.timeRange = range
    let vOut = AVAssetReaderTrackOutput(track: vt, outputSettings: [kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_420YpCbCr8BiPlanarVideoRange])
    reader.add(vOut)
    let writer = try AVAssetWriter(outputURL: outURL, fileType: .mp4)
    writer.shouldOptimizeForNetworkUse = true
    let vIn = AVAssetWriterInput(mediaType: .video, outputSettings: [
      AVVideoCodecKey: AVVideoCodecType.h264, AVVideoWidthKey: W, AVVideoHeightKey: H,
      AVVideoScalingModeKey: AVVideoScalingModeResizeAspectFill,
      AVVideoCompressionPropertiesKey: [AVVideoAverageBitRateKey: kbps * 1000,
        AVVideoProfileLevelKey: AVVideoProfileLevelH264HighAutoLevel,
        AVVideoMaxKeyFrameIntervalDurationKey: 2, AVVideoAllowFrameReorderingKey: true,
        AVVideoExpectedSourceFrameRateKey: fpsCap > 0 ? fpsCap : srcFps]])
    vIn.expectsMediaDataInRealTime = false
    writer.add(vIn)
    var aOut: AVAssetReaderTrackOutput? = nil, aIn: AVAssetWriterInput? = nil
    if wantAudio, let at = try await src.loadTracks(withMediaType: .audio).first {
      let o = AVAssetReaderTrackOutput(track: at, outputSettings: [AVFormatIDKey: kAudioFormatLinearPCM])
      reader.add(o); aOut = o
      let i = AVAssetWriterInput(mediaType: .audio, outputSettings: [AVFormatIDKey: kAudioFormatMPEG4AAC, AVNumberOfChannelsKey: 2, AVSampleRateKey: 44100, AVEncoderBitRateKey: 128000])
      i.expectsMediaDataInRealTime = false
      writer.add(i); aIn = i
    }
    reader.startReading(); writer.startWriting()
    writer.startSession(atSourceTime: range.start)
    let g = DispatchGroup()
    let minStep = fpsCap > 0 ? 1.0 / fpsCap - 0.002 : 0
    var last = -1.0
    g.enter()
    vIn.requestMediaDataWhenReady(on: DispatchQueue(label: "v")) {
      while vIn.isReadyForMoreMediaData {
        guard let sb = vOut.copyNextSampleBuffer() else { vIn.markAsFinished(); g.leave(); return }
        let t = CMSampleBufferGetPresentationTimeStamp(sb).seconds
        if minStep > 0 && last >= 0 && t - last < minStep { continue }
        last = t
        vIn.append(sb)
      }
    }
    if let aIn = aIn, let aOut = aOut {
      g.enter()
      aIn.requestMediaDataWhenReady(on: DispatchQueue(label: "a")) {
        while aIn.isReadyForMoreMediaData {
          guard let sb = aOut.copyNextSampleBuffer() else { aIn.markAsFinished(); g.leave(); return }
          aIn.append(sb)
        }
      }
    }
    g.notify(queue: .global()) {
      writer.endSession(atSourceTime: CMTimeAdd(range.start, range.duration))
      writer.finishWriting {
        if writer.status == .completed { print("ok \(W)x\(H)") } else { print("err \(String(describing: writer.error)) \(String(describing: reader.error))") }
        sem.signal()
      }
    }
  } catch { print("err \(error)"); sem.signal() }
}
sem.wait()
