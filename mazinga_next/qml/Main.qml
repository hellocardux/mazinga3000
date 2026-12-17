import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
ApplicationWindow {
    id: window
    visible: true
    width: 1200
    height: 780
    minimumWidth: 900
    minimumHeight: 600
    title: "Mazinga 3000 Next | Technical spike"
    property int page: 0
    property var sections: ["Overview", "Class Planning", "Network Analysis", "Data Hub", "Report Center", "Preferences", "Help & About"]
    background: Rectangle {
        gradient: Gradient {
            GradientStop { position: 0; color: "#F1F4F8" }
            GradientStop { position: 1; color: "#D7E4F2" }
        }
    }
    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 24
        spacing: 18
        FloatingCard {
            Layout.fillWidth: true
            Layout.preferredHeight: 64
            RowLayout {
                anchors.fill: parent
                anchors.margins: 18
                Text { text: "MAZINGA³"; color: "#233C60"; font.pixelSize: 23; font.bold: true }
                Text { text: "Academy / " + window.sections[window.page]; color: "#64748B"; Layout.fillWidth: true }
                Text { text: "DEMO DATA"; color: "#21966D"; font.bold: true }
            }
        }
        RowLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 20
            FloatingCard {
                Layout.preferredWidth: 224
                Layout.fillHeight: true
                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 14
                    spacing: 8
                    Repeater {
                        model: window.sections
                        delegate: Button {
                            required property int index
                            required property string modelData
                            text: modelData
                            Layout.fillWidth: true
                            implicitHeight: 46
                            onClicked: window.page = index
                            background: Rectangle { radius: 14; color: window.page === index ? "#DCE7FA" : "transparent" }
                            contentItem: Text { text: modelData; color: "#233C60"; verticalAlignment: Text.AlignVCenter; leftPadding: 12 }
                        }
                    }
                    Item { Layout.fillHeight: true }
                    Text { text: "MASERATI ACADEMY"; color: "#64748B"; font.pixelSize: 11 }
                }
            }
            FloatingCard {
                Layout.fillWidth: true
                Layout.fillHeight: true
                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 28
                    spacing: 18
                    Text { text: window.sections[window.page]; color: "#233C60"; font.pixelSize: 32; font.bold: true }
                    Text { text: window.page === 0 ? "Training Intelligence Workspace" : window.page === 1 ? "Define scope / Review demand / Export plan" : "Section shell - implementation pending"; color: "#64748B"; wrapMode: Text.WordWrap; Layout.fillWidth: true }
                    FloatingCard {
                        visible: window.page === 0
                        Layout.fillWidth: true
                        Layout.preferredHeight: 120
                        color: "#E9EFF6"
                        Column {
                            anchors.centerIn: parent
                            Text { text: "25"; font.pixelSize: 38; color: "#233C60"; font.bold: true }
                            Text { text: "Synthetic training assignments"; color: "#64748B" }
                        }
                    }
                    RowLayout {
                        visible: window.page === 1
                        Text { text: "Class capacity"; color: "#233C60" }
                        SpinBox { id: capacity; from: 1; to: 100; value: 12 }
                        FloatingButton { text: "Generate class plan"; onClicked: backend.calculate(capacity.value) }
                    }
                    Text { visible: window.page === 1; text: backend.result; color: "#233C60"; font.pixelSize: 20 }
                    FloatingButton { visible: window.page === 0; text: "Plan training sessions"; onClicked: window.page = 1 }
                    Item { Layout.fillHeight: true }
                }
            }
        }
    }
}
