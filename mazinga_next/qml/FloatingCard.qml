import QtQuick
import QtQuick.Effects
import QtQuick.Controls
import QtQuick.Window
Rectangle {
    id: card
    radius: 26
    color: Theme.surface
    border.color: "#EFFFFFFF"
    border.width: 1
    GlassSurface {
        anchors.fill: parent
        z: 0
        cornerRadius: card.radius
        tint: card.color
        wallpaper: GraphicsInfo.api !== GraphicsInfo.Software && card.Window.window && card.Window.window.glassWallpaper ? card.Window.window.glassWallpaper : null
    }
    layer.enabled: true
    layer.effect: MultiEffect {
        shadowEnabled: true
        shadowColor: "#25233C60"
        shadowBlur: 0.65
        shadowVerticalOffset: 6
    }
}
