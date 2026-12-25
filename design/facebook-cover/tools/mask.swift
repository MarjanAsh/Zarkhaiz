import Vision
import CoreImage
import AppKit
let a=CommandLine.arguments
let ci=CIImage(contentsOf:URL(fileURLWithPath:a[1]))!
let h=VNImageRequestHandler(ciImage:ci)
let r=VNGenerateForegroundInstanceMaskRequest()
let p=VNGeneratePersonSegmentationRequest(); p.qualityLevel = .accurate; p.outputPixelFormat=kCVPixelFormatType_OneComponent8
try h.perform([r,p])
let c=CIContext()
func save(_ i:CIImage,_ n:String){ try! c.writePNGRepresentation(of:i,to:URL(fileURLWithPath:n),format:.L8,colorSpace:CGColorSpace(name:CGColorSpace.linearGray)!) }
if let o=r.results?.first { print("instances",o.allInstances.count)
 for k in o.allInstances { let m=try o.generateScaledMaskForImage(forInstances:IndexSet(integer:k),from:h); save(CIImage(cvPixelBuffer:m),a[2]+"_fg\(k).png") } }
if let o=p.results?.first { save(CIImage(cvPixelBuffer:o.pixelBuffer),a[2]+"_person.png") }
