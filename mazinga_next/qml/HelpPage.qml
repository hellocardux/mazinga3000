import QtQuick
import QtQuick.Layouts
ColumnLayout {
    spacing: 16
    Repeater {
        model: [
            ["User guide","1. Data Hub: select the Training Gap Report and Reference Mapping, verify import settings, then load.\n2. Overview: review population and training gaps.\n3. Class Planning: select courses and filters, calculate demand, review and export.\n4. Network Analysis: select roles and optional geography, analyze and export.\n5. Report Center: find, open or remove history entries.\n6. Preferences: save defaults for the next launch."],
            ["Release history","3.0.0 — Official Windows release.\nBeta.1 — Windows portable distribution.\nAlpha.8 — Visual refinement.\nAlpha.7 — Quality and stability fixes.\nAlpha.6 — Report Center and preferences.\nAlpha.5 — Network Analysis.\nAlpha.4 — Class Planning.\nAlpha.3 — Data Hub and Overview.\nAlpha.2 — Floating application shell.\nAlpha.1 — Qt technical spike.\n2.5 Essential Edition — legacy multi-course planning and Excel exports."],
            ["About","Mazinga 3000 Next · 3.0.0\nMaserati Academy · Massimo Cardolicchio\nPython / PySide6 / Qt Quick / pandas / openpyxl\nLegacy calculation engine preserved.\nSupport: massimo.cardolicchio@maserati.com\nKnown issues: minor card halos and incomplete software rendering."]
        ]
        FloatingCard {
            required property var modelData
            Layout.fillWidth: true; Layout.preferredHeight: content.implicitHeight+48
            ColumnLayout {
                id: content
                anchors.fill: parent; anchors.margins: 24; spacing: 12
                Text { text: modelData[0]; color: Theme.ink; font.pixelSize: 22; font.bold: true }
                Text { text: modelData[1]; color: Theme.ink; Layout.fillWidth: true; wrapMode: Text.WordWrap; lineHeight: 1.4 }
            }
        }
    }
}
