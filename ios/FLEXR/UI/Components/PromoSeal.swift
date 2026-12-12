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

    /// Vollflächig im Marken-Orange mit dunkler Schrift wie die orangen
    /// Knöpfe (DESIGN.md Punkt 3) - gleiches Bild wie in der Web-App.
    private func content(_ status: PromoStatus) -> some View {
        let ink = FlexrColor.plateInk
        let left = status.left
        let countText = left == 1 ? s(.promoSealCountOne, left) : s(.promoSealCount, left, status.slotsTotal)
        let a11y = left == 1
            ? s(.promoSealA11yOne, status.months, left)
            : s(.promoSealA11y, status.months, left, status.slotsTotal)
        let fine = variant == .gate
            ? s(.promoSealFineGate, status.months)
            : s(.promoSealFine, status.slotsTotal)

        return VStack(alignment: .leading, spacing: 0) {
            HStack(spacing: 6) {
                Text(s(.promoSealEyebrow, status.slotsTotal).uppercased())
                    .font(FlexrFont.oswald(11.5, weight: 600))
                    .tracking(1.8)
                Spacer(minLength: 8)
                Circle().fill(ink).frame(width: 7, height: 7)
                Text(s(.promoSealLive).uppercased())
                    .font(FlexrFont.oswald(11.5, weight: 600))
                    .tracking(1.8)
            }
            Text(s(.promoSealHead, status.months).uppercased())
                .font(FlexrFont.oswald(24, weight: 700))
                .padding(.top, 6)
                .padding(.bottom, 4)
            Text(highlighted(countText, number: left))
                .font(FlexrFont.workSans(14.5, weight: 600))
            GeometryReader { geo in
                ZStack(alignment: .leading) {
                    Capsule().fill(ink.opacity(0.2))
                    Capsule().fill(ink)
                        .frame(width: geo.size.width * status.fraction)
                }
            }
            .frame(height: 6)
            .padding(.vertical, 8)
            Text(fine)
                .font(FlexrFont.workSans(12))
                .foregroundStyle(ink.opacity(0.8))
                .fixedSize(horizontal: false, vertical: true)
        }
        .foregroundStyle(ink)
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(.horizontal, 16)
        .padding(.top, 13)
        .padding(.bottom, 14)
        .background(FlexrColor.plate, in: RoundedRectangle(cornerRadius: 16))
        .accessibilityElement(children: .ignore)
        .accessibilityLabel(a11y)
    }

    /// Die Zahl groß in Oswald hervorheben, wie im Web.
    private func highlighted(_ text: String, number: Int) -> AttributedString {
        var attributed = AttributedString(text)
        if let range = attributed.range(of: String(number)) {
            attributed[range].font = FlexrFont.oswald(28, weight: 700)
        }
        return attributed
    }
}
