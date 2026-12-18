import QtQuick
import QtQuick.Effects
Rectangle {
    radius: 26
    color: Theme.surface
    border.color: "#F2FFFFFF"
    border.width: 1
    layer.enabled: true
    layer.effect: MultiEffect {
        shadowEnabled: true
        shadowColor: "#20233C60"
        shadowBlur: 0.6
        shadowVerticalOffset: 8
    }
}
