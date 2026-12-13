import AppKit
import CoreImage
// Le carton de fin avec un code QR dessiné comme l'aquarium : des bulles sur une vitre claire, une bulle dorée au centre.
// usage : carton-qr sortie.png fond.jpg adresse
let a = CommandLine.arguments
let W = 1152, H = 720
let adresse = a[3]

// La grille du code, niveau de correction le plus haut (la bulle dorée en cache le centre)
let filtre = CIFilter(name: "CIQRCodeGenerator")!
filtre.setValue(adresse.data(using: .utf8)!, forKey: "inputMessage")
filtre.setValue("H", forKey: "inputCorrectionLevel")
let ci = CIContext()
let brut = ci.createCGImage(filtre.outputImage!, from: filtre.outputImage!.extent)!
let nb = brut.width
var gris = [UInt8](repeating: 0, count: nb * nb)
let g = CGContext(data: &gris, width: nb, height: nb, bitsPerComponent: 8, bytesPerRow: nb, space: CGColorSpaceCreateDeviceGray(), bitmapInfo: 0)!
g.draw(brut, in: CGRect(x: 0, y: 0, width: nb, height: nb))
var plein = { (x: Int, y: Int) -> Bool in gris[y * nb + x] < 128 }
// La marge blanche du générateur est retirée
var bord = 0
while !plein(bord, bord) { bord += 1 }
let n = nb - 2 * bord
let module = { (x: Int, y: Int) -> Bool in plein(x + bord, y + bord) }   // y vers le bas

let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: W, pixelsHigh: H, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)!
let c = NSGraphicsContext.current!.cgContext

// Le fond : l'aquarium, flou et assombri
let fond = CIImage(contentsOf: URL(fileURLWithPath: a[2]))!
let flou = fond.clampedToExtent().applyingFilter("CIGaussianBlur", parameters: ["inputRadius": 14]).cropped(to: fond.extent)
c.draw(ci.createCGImage(flou, from: fond.extent)!, in: CGRect(x: 0, y: 0, width: W, height: H))
c.setFillColor(NSColor(red: 0.0, green: 0.05, blue: 0.07, alpha: 0.62).cgColor)
c.fill(CGRect(x: 0, y: 0, width: W, height: H))

// La vitre claire qui porte le code, avec son halo
let cote: CGFloat = 430, marge: CGFloat = 3.2
let pas = cote / (CGFloat(n) + 2 * marge)
let vitre = CGRect(x: 1152 - 96 - cote, y: (720 - cote) / 2, width: cote, height: cote)
let forme = CGPath(roundedRect: vitre, cornerWidth: 30, cornerHeight: 30, transform: nil)
c.saveGState()
c.setShadow(offset: .zero, blur: 60, color: NSColor(red: 0.45, green: 0.95, blue: 1.0, alpha: 0.55).cgColor)
c.setFillColor(NSColor(red: 0.92, green: 0.99, blue: 1.0, alpha: 1).cgColor)
c.addPath(forme); c.fillPath()
c.restoreGState()
c.saveGState()
c.addPath(forme); c.clip()
let degrade = CGGradient(colorsSpace: CGColorSpaceCreateDeviceRGB(), colors: [NSColor(red: 0.95, green: 1.0, blue: 1.0, alpha: 1).cgColor, NSColor(red: 0.80, green: 0.95, blue: 0.97, alpha: 1).cgColor] as CFArray, locations: [0, 1])!
c.drawLinearGradient(degrade, start: CGPoint(x: vitre.minX, y: vitre.maxY), end: CGPoint(x: vitre.maxX, y: vitre.minY), options: [])
c.restoreGState()

let x0 = vitre.minX + marge * pas, yhaut = vitre.maxY - marge * pas
let centre = { (x: CGFloat, y: CGFloat) -> CGPoint in CGPoint(x: x0 + x * pas, y: yhaut - y * pas) }
let encre = NSColor(red: 0.01, green: 0.17, blue: 0.21, alpha: 1).cgColor
let dans_un_repere = { (x: Int, y: Int) -> Bool in (x < 7 && y < 7) || (x >= n - 7 && y < 7) || (x < 7 && y >= n - 7) }
let milieu = CGFloat(n) / 2, rayon_or: CGFloat = 3.0, vide: CGFloat = 3.7

// Les modules : des bulles
c.setFillColor(encre)
for y in 0..<n { for x in 0..<n {
    if !module(x, y) || dans_un_repere(x, y) { continue }
    if hypot(CGFloat(x) + 0.5 - milieu, CGFloat(y) + 0.5 - milieu) < vide { continue }
    let p = centre(CGFloat(x) + 0.5, CGFloat(y) + 0.5), r = pas * 0.46
    c.fillEllipse(in: CGRect(x: p.x - r, y: p.y - r, width: 2 * r, height: 2 * r))
} }
// Les trois repères : un anneau arrondi et son cœur
for (rx, ry) in [(0, 0), (n - 7, 0), (0, n - 7)] {
    let p = centre(CGFloat(rx) + 3.5, CGFloat(ry) + 3.5)
    let carre = { (demi: CGFloat, arrondi: CGFloat) -> CGPath in CGPath(roundedRect: CGRect(x: p.x - demi * pas, y: p.y - demi * pas, width: 2 * demi * pas, height: 2 * demi * pas), cornerWidth: arrondi * pas, cornerHeight: arrondi * pas, transform: nil) }
    c.setStrokeColor(encre); c.setLineWidth(pas)
    c.addPath(carre(3.0, 1.6)); c.strokePath()
    c.addPath(carre(1.5, 0.9)); c.fillPath()
}
// La bulle dorée, au centre
let o = centre(milieu, milieu), R = rayon_or * pas
c.saveGState()
c.setShadow(offset: .zero, blur: 14, color: NSColor(red: 1.0, green: 0.72, blue: 0.2, alpha: 0.8).cgColor)
c.setFillColor(NSColor(red: 1.0, green: 0.80, blue: 0.42, alpha: 1).cgColor)
c.fillEllipse(in: CGRect(x: o.x - R, y: o.y - R, width: 2 * R, height: 2 * R))
c.restoreGState()
c.saveGState()
c.addEllipse(in: CGRect(x: o.x - R, y: o.y - R, width: 2 * R, height: 2 * R)); c.clip()
let or = CGGradient(colorsSpace: CGColorSpaceCreateDeviceRGB(), colors: [NSColor(red: 1.0, green: 0.97, blue: 0.80, alpha: 1).cgColor, NSColor(red: 1.0, green: 0.80, blue: 0.40, alpha: 1).cgColor, NSColor(red: 0.86, green: 0.55, blue: 0.14, alpha: 1).cgColor] as CFArray, locations: [0, 0.55, 1])!
c.drawRadialGradient(or, startCenter: CGPoint(x: o.x - R * 0.35, y: o.y + R * 0.4), startRadius: 0, endCenter: o, endRadius: R, options: [.drawsAfterEndLocation])
c.restoreGState()
c.setFillColor(NSColor(white: 1, alpha: 0.85).cgColor)
c.fillEllipse(in: CGRect(x: o.x - R * 0.55, y: o.y + R * 0.25, width: R * 0.34, height: R * 0.24))

// Le texte, à gauche
func ecrire(_ texte: String, _ taille: CGFloat, _ y: CGFloat, _ poids: NSFont.Weight, _ couleur: NSColor, _ espace: CGFloat = 0.02) {
    let ombre = NSShadow(); ombre.shadowColor = NSColor(white: 0, alpha: 0.6); ombre.shadowBlurRadius = 10
    NSAttributedString(string: texte, attributes: [.font: NSFont.systemFont(ofSize: taille, weight: poids), .foregroundColor: couleur, .kern: taille * espace, .shadow: ombre]).draw(at: NSPoint(x: 96, y: y))
}
let clair = NSColor(red: 0.93, green: 0.99, blue: 1.0, alpha: 1)
ecrire("À vous", 84, 400, .semibold, clair)
ecrire("de jouer.", 84, 306, .semibold, clair)
ecrire("La fenêtre se joue en ligne,", 25, 236, .light, clair.withAlphaComponent(0.92))
ecrire("à la main ou devant la webcam.", 25, 202, .light, clair.withAlphaComponent(0.92))
ecrire("REFLET : LA FENÊTRE  ·  PHILIPPE VERLAIN", 14, 110, .medium, NSColor(red: 1.0, green: 0.84, blue: 0.51, alpha: 1), 0.16)
try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: a[1]))
print("modules", n)
