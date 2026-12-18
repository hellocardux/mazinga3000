import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
ColumnLayout {
    id: root
    property var options: []
    property var selected: []
    property string label: ""
    signal edited()
    function clear() { selected = []; search.text = ""; edited() }
    Text { text: root.label + " (" + root.selected.length + ")"; color: Theme.ink; font.bold: true }
    TextField { id: search; Layout.fillWidth: true; placeholderText: "Search..." }
    RowLayout {
        Button { text: "Select visible"; onClicked: { let a = root.selected.slice(); for(let v of root.options) if(v.toLowerCase().includes(search.text.toLowerCase()) && !a.includes(v)) a.push(v); root.selected=a; root.edited() } }
        Button { text: "Clear"; onClicked: root.clear() }
    }
    ListView {
        Layout.fillWidth: true
        Layout.preferredHeight: 220
        clip: true
        model: root.options.filter(v => v.toLowerCase().includes(search.text.toLowerCase()))
        ScrollBar.vertical: ScrollBar {}
        delegate: CheckBox {
            required property string modelData
            width: ListView.view.width
            text: modelData
            checked: root.selected.includes(modelData)
            onClicked: { let a=root.selected.slice(); let i=a.indexOf(modelData); if(i>=0) a.splice(i,1); else a.push(modelData); root.selected=a; root.edited() }
        }
    }
}
