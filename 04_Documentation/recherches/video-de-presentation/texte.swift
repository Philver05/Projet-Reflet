import AppKit
// usage : texte sortie.png fond(0|1) puis triplets "texte|taille|y" (y depuis le bas, x centré si cx=1)
let a = CommandLine.arguments
let W = 1152, H = 720
let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: W, pixelsHigh: H, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
let ctx = NSGraphicsContext(bitmapImageRep: rep)!
NSGraphicsContext.current = ctx
if a[2] == "1" { NSColor.black.setFill(); NSRect(x: 0, y: 0, width: W, height: H).fill() }
for ligne in a[3...] {
    let p = ligne.components(separatedBy: "|")
    let taille = CGFloat(Double(p[1])!), y = CGFloat(Double(p[2])!)
    let poids: NSFont.Weight = p.count > 3 && p[3] == "gras" ? .semibold : .light
    let ombre = NSShadow(); ombre.shadowColor = NSColor(white: 0, alpha: 0.6); ombre.shadowBlurRadius = 8
    let attr: [NSAttributedString.Key: Any] = [.font: NSFont.systemFont(ofSize: taille, weight: poids), .foregroundColor: NSColor(white: 1, alpha: 0.95), .kern: taille * 0.04, .shadow: ombre]
    let s = NSAttributedString(string: p[0], attributes: attr)
    let l = s.size().width
    s.draw(at: NSPoint(x: (p.count > 4 ? CGFloat(Double(p[4])!) : CGFloat(W) / 2) - l / 2, y: y))
}
try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: a[1]))
