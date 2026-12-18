import QtQuick
import QtQuick.Layouts
ColumnLayout {
    signal navigate(int index)
    spacing: 24
    RowLayout {
        Layout.fillWidth: true
        spacing: 24
        KpiCard { Layout.fillWidth: true; label: "Network population"; value: "2,480"; detail: "Illustrative staff members" }
        KpiCard { Layout.fillWidth: true; label: "Staff with training gaps"; value: "846"; detail: "34.1% of population" }
        KpiCard { Layout.fillWidth: true; label: "Available courses"; value: "38"; detail: "Illustrative dataset" }
    }
    RowLayout {
        Layout.fillWidth: true
        spacing: 20
        FloatingCard {
            Layout.fillWidth: true
            Layout.preferredHeight: 300
            ColumnLayout {
                anchors.fill: parent
                anchors.margins: 24
                spacing: 16
                Text { text: "Training gaps by region"; font.family: Theme.family; font.pixelSize: 18; font.weight: Font.DemiBold; color: Theme.ink }
                Repeater {
                    model: [{name:"EMEA",count:342},{name:"Americas",count:231},{name:"APAC",count:169},{name:"MEIA",count:104}]
                    RowLayout {
                        required property var modelData
                        Layout.fillWidth: true
                        Text { text: modelData.name; color: Theme.ink; Layout.preferredWidth: 90 }
                        Rectangle {
                            Layout.fillWidth: true; height: 12; radius: 6; color: "#E2EAF4"
                            Rectangle { width: parent.width * modelData.count / 342; height: 12; radius: 6; color: Theme.accent }
                        }
                        Text { text: modelData.count; color: Theme.ink; Layout.preferredWidth: 36 }
                    }
                }
                Item { Layout.fillHeight: true }
            }
        }
        FloatingCard {
            Layout.preferredWidth: 300
            Layout.preferredHeight: 300
            ColumnLayout {
                anchors.fill: parent
                anchors.margins: 24
                spacing: 22
                Text { text: "Quick actions"; font.family: Theme.family; font.pixelSize: 18; font.weight: Font.DemiBold; color: Theme.ink }
                FloatingButton { Layout.fillWidth: true; text: "Plan training sessions"; onClicked: navigate(1) }
                FloatingButton { Layout.fillWidth: true; secondary: true; text: "Explore the network"; onClicked: navigate(2) }
                Item { Layout.fillHeight: true }
            }
        }
    }
    FloatingCard {
        Layout.fillWidth: true
        Layout.preferredHeight: 160
        Column {
            anchors.fill: parent
            anchors.margins: 24
            spacing: 16
            Text { text: "Current dataset"; color: Theme.ink; font.pixelSize: 18; font.weight: Font.DemiBold }
            Text { text: "Training Gap Report.xlsx  ·  Reference Mapping"; color: Theme.ink; font.pixelSize: 16 }
            Text { text: "Illustrative dashboard only · No workbook loaded"; color: Theme.muted }
        }
    }
}
