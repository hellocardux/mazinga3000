import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
ColumnLayout {
    spacing: 16
    RowLayout {
        Layout.fillWidth: true
        TextField { id: search; Layout.fillWidth: true; placeholderText: "Search reports..." }
        ComboBox { id: kind; model: ["All reports","Class Planning","Network Analysis"] }
        FloatingButton { secondary: true; text: "Refresh"; onClicked: system.refresh() }
    }
    Text { visible: !!system.error; text: system.error; color: Theme.danger; Layout.fillWidth: true; wrapMode: Text.WordWrap }
    Repeater {
        id: results
        model: system.reports.filter(r => (kind.currentIndex===0 || r.kind===kind.currentText) && (r.name+" "+r.path+" "+r.date).toLowerCase().includes(search.text.toLowerCase()))
        FloatingCard {
            required property var modelData
            Layout.fillWidth: true; Layout.preferredHeight: content.implicitHeight+32
            ColumnLayout {
                id: content
                anchors.fill: parent; anchors.margins: 16
                Text { text: modelData.name; color: Theme.ink; font.bold: true; Layout.fillWidth: true; wrapMode: Text.WordWrap }
                Text { text: modelData.kind+" · "+modelData.date+" · "+(modelData.exists?"Available":"Missing"); color: modelData.exists?Theme.muted:Theme.danger }
                Text { text: modelData.path; color: Theme.muted; Layout.fillWidth: true; wrapMode: Text.WrapAnywhere }
                RowLayout {
                    FloatingButton { text: "View report"; enabled: modelData.exists; onClicked: system.open(modelData.path,false) }
                    FloatingButton { text: "Open folder"; secondary: true; onClicked: system.open(modelData.path,true) }
                    FloatingButton { text: "Remove from history"; secondary: true; onClicked: system.remove(modelData.path) }
                }
            }
        }
    }
    Text { visible: results.count===0; text: "No matching reports."; color: Theme.muted }
    Text { text: "Removing a history entry does not delete the workbook."; color: Theme.muted }
}
