import SwiftUI

/// Siegel mit Livezähler für die Premium-Aktion (seit 12.12.2026, wie
/// `frontend/promo-seal.js` in der Web-App und `PromoSeal.kt` in Android).
///
/// Zeigt die echte Restzahl aus `GET /api/billing/promo` (Entscheidung des
/// Betreibers) und fragt jede Minute neu, solange der Bildschirm sichtbar ist
/// und die App im Vordergrund läuft. Läuft keine Aktion oder ist der Server
/// nicht erreichbar, zeichnet es nichts - es verschwindet also von selbst,
/// wenn die Plätze vergeben sind.
enum PromoSealVariant {
    case register
    case gate
}

struct PromoSeal: View {
    @Environment(LanguageStore.self) private var languageStore
    @Environment(AppContainer.self) private var container
    @Environment(\.scenePhase) private var scenePhase
    private var s: FlexrStrings { languageStore.strings }

    let variant: PromoSealVariant
    /// Abstand nach oben - nur, wenn das Siegel auch gezeigt wird.
    var topPadding: CGFloat = 0

    @State private var status: PromoStatus?

    static let refreshInterval: Duration = .seconds(60)

    var body: some View {
        // Ein VStack statt Group: Eine leere Group ist keine Ansicht, ihr
        // .task liefe nie an - und ohne ersten Abruf gäbe es nie ein Siegel.
        VStack(spacing: 0) {
            if let status, status.visible {
                content(status)
                    .padding(.top, topPadding)
            }
        }
        // Neu starten bei Rückkehr in den Vordergrund; im Hintergrund nicht fragen.
        .task(id: scenePhase) {
            guard scenePhase == .active else { return }
            while !Task.isCancelled {
                if let neu = try? await container.billing.promoStatus() {
                    status = neu
                    if !neu.visible { break }   // Aktion vorbei: nicht weiter fragen
                }
                try? await Task.sleep(for: Self.refreshInterval)
            }
        }
    }

    /// Gestaltung wie im Web (DESIGN.md): runder Lime-Stempel auf flacher
    /// dunkler Karte, Restzahl groß in Oswald, Stand als 20 Striche
    /// (frei = Kreide, vergeben = Stahl). Keine Verläufe, keine Eyebrow-Zeile.
    private func content(_ status: PromoStatus) -> some View {
        let left = status.left
        let a11y = left == 1
            ? s(.promoSealA11yOne, status.months, left)
            : s(.promoSealA11y, status.months, left, status.slotsTotal)
        let fine = variant == .gate
            ? s(.promoSealFineGate, status.months)
            : s(.promoSealFine, status.slotsTotal)
        let freeTicks = min(max((left * Self.ticks + status.slotsTotal - 1) / status.slotsTotal, 1), Self.ticks)

        return VStack(alignment: .leading, spacing: 0) {
            HStack(alignment: .center, spacing: 14) {
                PromoStamp(
                    months: status.months,
                    ring: s(.promoSealRing, status.slotsTotal).uppercased(),
                    monthsLabel: s(.promoSealMonths).uppercased()
                )
                .frame(width: 100, height: 100)

                VStack(alignment: .leading, spacing: 4) {
                    HStack(alignment: .lastTextBaseline, spacing: 3) {
                        Text("\(left)")
                            .font(FlexrFont.oswald(52, weight: 700))
                            .foregroundStyle(FlexrColor.chalk)
                        Text("/\(status.slotsTotal)")
                            .font(FlexrFont.oswald(20, weight: 500))
                            .foregroundStyle(FlexrColor.chalkDim)
                    }
                    HStack(spacing: 7) {
                        Circle().fill(FlexrColor.lime).frame(width: 8, height: 8)
                        (Text((left == 1 ? s(.promoSealLabelOne) : s(.promoSealLabel)).uppercased() + " · ")
                            .foregroundColor(FlexrColor.chalk)
                         + Text(s(.promoSealLive).uppercased()).foregroundColor(FlexrColor.lime))
                            .font(FlexrFont.oswald(13))
                            .tracking(1)
                    }
                }
            }

            HStack(spacing: 4) {
                ForEach(0..<Self.ticks, id: \.self) { i in
                    RoundedRectangle(cornerRadius: 4)
                        .fill(i < freeTicks ? FlexrColor.chalk : FlexrColor.steel)
                        .frame(height: 14)
                }
            }
            .padding(.top, 14)
            .padding(.bottom, 10)

            Text(fine)
                .font(FlexrFont.workSans(12))
                .foregroundStyle(FlexrColor.chalkDim)
                .fixedSize(horizontal: false, vertical: true)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(.leading, 16)
        .padding(.trailing, 18)
        .padding(.top, 14)
        .padding(.bottom, 15)
        .background(FlexrColor.surface, in: RoundedRectangle(cornerRadius: 20))
        .overlay(RoundedRectangle(cornerRadius: 20).stroke(Color.white.opacity(0.1), lineWidth: 1))
        .accessibilityElement(children: .ignore)
        .accessibilityLabel(a11y)
    }

    private static let ticks = 20
}

/// Runder Lime-Stempel: gewellter Rand (18 Wellen), feiner Innenkreis,
/// umlaufende Schrift, die sich in 40 s einmal dreht, in der Mitte die
/// Monate. Leicht schräg wie aufgestempelt. Maße wie im Web-SVG (Basis 120).
private struct PromoStamp: View {
    let months: Int
    let ring: String
    let monthsLabel: String

    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @State private var spin = 0.0

    private static let ink = Color(hex: 0x191008)

    var body: some View {
        GeometryReader { geo in
            let side = min(geo.size.width, geo.size.height)
            let unit = side / 120
            ZStack {
                WavyCircle(waves: 18, amplitude: 2.6 / 57)
                    .fill(FlexrColor.lime)
                    .frame(width: 114 * unit, height: 114 * unit)
                Circle()
                    .stroke(Self.ink.opacity(0.35), lineWidth: unit)
                    .frame(width: 66 * unit, height: 66 * unit)
                ringText(radius: 44 * unit, size: 11 * unit)
                    .rotationEffect(.degrees(spin))
                VStack(spacing: 0) {
                    Text("\(months)")
                        .font(FlexrFont.oswald(38 * unit, weight: 700))
                    Text(monthsLabel)
                        .font(FlexrFont.oswald(9.5 * unit, weight: 600))
                        .tracking(1.2)
                }
                .foregroundStyle(Self.ink)
            }
            .frame(width: side, height: side)
        }
        .rotationEffect(.degrees(-10))
        .onAppear {
            guard !reduceMotion else { return }
            withAnimation(.linear(duration: 40).repeatForever(autoreverses: false)) { spin = 360 }
        }
    }

    /// Jedes Zeichen gleichmäßig auf dem Kreis verteilt, oben beginnend.
    private func ringText(radius: CGFloat, size: CGFloat) -> some View {
        let chars = Array(ring)
        return ZStack {
            ForEach(chars.indices, id: \.self) { i in
                let angle = Double(i) / Double(max(chars.count, 1)) * 360
                Text(String(chars[i]))
                    .font(FlexrFont.oswald(size, weight: 600))
                    .foregroundStyle(Self.ink)
                    .offset(y: -radius)
                    .rotationEffect(.degrees(angle))
            }
        }
    }
}

/// Kreis mit gewelltem Rand: Radius schwankt um `amplitude` (Anteil vom Radius).
private struct WavyCircle: Shape {
    let waves: Int
    let amplitude: CGFloat

    func path(in rect: CGRect) -> Path {
        let c = CGPoint(x: rect.midX, y: rect.midY)
        let base = min(rect.width, rect.height) / 2 / (1 + amplitude)
        var path = Path()
        for i in 0...180 {
            let a = Double(i) / 180 * 2 * .pi
            let r = base * (1 + amplitude * CGFloat(cos(a * Double(waves))))
            let p = CGPoint(x: c.x + r * CGFloat(cos(a)), y: c.y + r * CGFloat(sin(a)))
            if i == 0 { path.move(to: p) } else { path.addLine(to: p) }
        }
        path.closeSubpath()
        return path
    }
}
