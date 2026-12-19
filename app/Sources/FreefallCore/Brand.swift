import Foundation

/// Fennick's own name and switches, in one place. Fennick is a renamed copy of
/// Freefall (MIT, see NOTICE.md); internal module names still say Freefall so
/// upstream fixes merge cleanly.
public enum Brand {
    public static let name = "Fennick"

    /// Off on purpose: the built-in updater checks upstream Freefall's GitHub
    /// releases, which would offer Freefall builds, not Fennick. Update Fennick
    /// by pulling upstream code and rebuilding (FENNICK.md, "Getting updates").
    public static let builtInUpdates = false

    // Modes (Fennick Photo, Fennick 360 and so on) will hang off here later:
    // a mode = a name, the one app it is locked to, and its own guide text.
    // See FENNICK.md, "Adding a mode later". None are built yet.
}
