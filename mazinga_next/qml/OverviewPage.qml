import QtQuick
import QtQuick.Layouts
ColumnLayout {
    signal navigate(int index)
    spacing: 24
    RowLayout {
        Layout.fillWidth: true
        spacing: 24
        KpiCard { Layout.fillWidth: true; label: "Network population"; value: dataset.ready ? String(dataset.summary.population) : "—"; detail: "Unique staff members" }
        KpiCard { Layout.fillWidth: true; label: "Staff with training gaps"; value: dataset.ready ? String(dataset.summary.gaps) : "—"; detail: dataset.ready ? dataset.summary.percent + "% of population" : "No dataset" }
        KpiCard { Layout.fillWidth: true; label: "Available courses"; value: dataset.ready ? String(dataset.summary.courses) : "—"; detail: "In current dataset" }
    }
    RowLayout {
        Layout.fillWidth: true
        spacing: 20
        FloatingCard {
            Layout.fillWidth: true
            Layout.preferredHeight: Math.max(300, 90 + (dataset.ready ? dataset.summary.regions.length : 0)*35)
            ColumnLayout {
                anchors.fill: parent
                anchors.margins: 24
                spacing: 16
                Text { text: "Training gaps by region"; font.family: Theme.family; font.pixelSize: 18; font.weight: Font.DemiBold; color: Theme.ink }
                Repeater {
                    model: dataset.ready ? dataset.summary.regions : []
                    RowLayout {
                        required property var modelData
                        Layout.fillWidth: true
                        Text { text: modelData.name; color: Theme.ink; Layout.preferredWidth: 90 }
                        Rectangle {
                            Layout.fillWidth: true; height: 12; radius: 6; color: "#E2EAF4"
                            Rectangle { width: parent.width * modelData.count / (dataset.summary.maximum || 1); height: 12; radius: 6; color: Theme.accent }
                        }
                        Text { text: modelData.count; color: Theme.ink; Layout.preferredWidth: 36 }
                    }
                }
                Item { Layout.fillHeight: true }
            }
        }
        FloatingCard {
            Layout.preferredWidth: 260
            Layout.preferredHeight: 300
            ColumnLayout {
                anchors.fill: parent
                anchors.margins: 24
                spacing: 22
                Text { text: "Quick actions"; font.family: Theme.family; font.pixelSize: 18; font.weight: Font.DemiBold; color: Theme.ink }
                FloatingButton { Layout.fillWidth: true; text: "Plan training sessions"; onClicked: navigate(1) }
                FloatingButton { Layout.fillWidth: true; secondary: true; text: "Explore the network"; onClicked: navigate(2) }
                FloatingButton { Layout.fillWidth: true; text: "Open Data Hub"; secondary: true; onClicked: navigate(3) }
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
            Text { width: parent.width; wrapMode: Text.WrapAnywhere; text: dataset.ready ? dataset.summary.report + " · " + dataset.summary.mapping : "No dataset loaded"; color: Theme.ink; font.pixelSize: 16 }
            Text { text: dataset.ready ? "Loaded: " + dataset.summary.loaded : "Open Data Hub to get started"; color: Theme.muted }
        }
    }
}
