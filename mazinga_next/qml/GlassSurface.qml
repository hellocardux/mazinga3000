import QtQuick
import QtQuick.Effects
Item {
    id: root
    property real cornerRadius: 26
    property color tint: "#BFFFFFFF"
    property Item wallpaper: null
    property rect sampleRect: Qt.rect(0,0,width,height)
    function updateSample() {
        if (!wallpaper || !visible || width<=0 || height<=0) return
        const p=mapToItem(wallpaper,0,0)
        const r=Qt.rect(p.x,p.y,width,height)
        if (sampleRect.x!==r.x || sampleRect.y!==r.y || sampleRect.width!==r.width || sampleRect.height!==r.height) sampleRect=r
    }
    FrameAnimation { running: root.visible && !!root.wallpaper; onTriggered: root.updateSample() }
    Connections { target: root.wallpaper; function onWidthChanged() { sample.scheduleUpdate() } function onHeightChanged() { sample.scheduleUpdate() } }
    ShaderEffectSource {
        id: sample
        anchors.fill: parent
        sourceItem: root.wallpaper
        sourceRect: root.sampleRect
        live: false
        onSourceRectChanged: scheduleUpdate()
        onSourceItemChanged: scheduleUpdate()
        visible: false
    }
    Rectangle {
        id: mask
        anchors.fill: parent
        radius: root.cornerRadius
        visible: false
        layer.enabled: true
    }
    MultiEffect {
        anchors.fill: parent
        source: sample
        visible: !!root.wallpaper
        maskEnabled: true
        maskSource: mask
        autoPaddingEnabled: false
    }
    Rectangle {
        anchors.fill: parent
        radius: root.cornerRadius
        color: root.tint
        border.color: "#EFFFFFFF"
        border.width: 1
    }
}
