import QtQuick
import QtQuick.Controls
Button {
    id: control
    property bool secondary: false
    implicitHeight: 44
    implicitWidth: Math.max(112, contentItem.implicitWidth + 32)
    hoverEnabled: true
    contentItem: Text {
        text: control.text
        color: control.secondary ? Theme.ink : "white"
        opacity: control.enabled ? 1 : 0.5
        scale: control.down ? 0.97 : 1
        Behavior on scale { NumberAnimation { duration: 100 } }5
        elide: Text.ElideRight
        font.family: Theme.family
        font.weight: Font.DemiBold
        font.pixelSize: 14
        horizontalAlignment: Text.AlignHCenter
        verticalAlignment: Text.AlignVCenter
    }
    background: Rectangle {
        radius: control.secondary ? 18 : 22
        color: control.secondary ? (control.hovered ? Theme.active : "white") : (control.down ? "#203B61" : control.hovered ? "#365C8D" : Theme.primary)
        opacity: control.enabled ? 1 : 0.5
        border.width: control.activeFocus ? 2 : 0
        border.color: Theme.accent
        Behavior on color { ColorAnimation { duration: Theme.motion } }
    }
}
