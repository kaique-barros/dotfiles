import QtQuick
import Quickshell
import Quickshell.Io
import Quickshell.Wayland

ShellRoot {
    id: root

    // intensidade salva em disco, para lembrar o valor ao ligar de novo
    FileView {
        path: Quickshell.statePath("papel.json")
        blockLoading: true
        printErrors: false
        onAdapterUpdated: writeAdapter()

        JsonAdapter {
            id: estado
            property int intensidade: 50 // 0 a 100
        }
    }

    function ajustar(valor: int): void {
        estado.intensidade = Math.max(0, Math.min(100, valor));
    }

    IpcHandler {
        target: "papel"

        function mais(): void { root.ajustar(estado.intensidade + 10); }
        function menos(): void { root.ajustar(estado.intensidade - 10); }
        function definir(valor: int): void { root.ajustar(valor); }
        function ver(): int { return estado.intensidade; }
    }

    Variants {
        model: Quickshell.screens

        PanelWindow {
            required property var modelData
            screen: modelData
            color: "transparent"
            mask: Region {} // cliques passam direto
            WlrLayershell.layer: WlrLayer.Overlay
            WlrLayershell.namespace: "grayscale"
            WlrLayershell.keyboardFocus: WlrKeyboardFocus.None
            exclusionMode: ExclusionMode.Ignore
            anchors { top: true; bottom: true; left: true; right: true }

            Image {
                anchors.fill: parent
                source: Qt.resolvedUrl("papel.png")
                fillMode: Image.Tile
                opacity: estado.intensidade / 100
            }
        }
    }
}
