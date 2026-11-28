"""A small, inspectable Langflow component for the Ankaraofis Store workshop."""
from lfx.custom.custom_component.component import Component
from lfx.io import IntInput, MessageTextInput, Output, StrInput
from lfx.schema.message import Message


class AnkaraContextMeter(Component):
    display_name = "Context Penceresi"
    description = "Modele giden kaynak metnini aynen korur; token sayısını ve okunabilir önizlemeyi gösterir."
    icon = "scan-text"
    name = "AnkaraContextMeter"

    inputs = [
        MessageTextInput(name="context_text", display_name="Kaynak metni", required=True),
        StrInput(name="label", display_name="Etiket", value="RAG · seçilen parçalar"),
        IntInput(
            name="preview_characters", display_name="Önizleme karakter sınırı",
            value=14000, advanced=True,
            info="Yalnızca ekrandaki önizlemeyi kısaltır. Modele giden context değişmez.",
        ),
    ]
    outputs = [
        Output(display_name="Context → modele", name="context", method="build_context", group_outputs=True),
        Output(display_name="Ölçüm → ekrana", name="inspection", method="build_inspection", group_outputs=True),
    ]

    def _text(self) -> str:
        value = self.context_text
        return value.text if isinstance(value, Message) else str(value or "")

    def build_context(self) -> Message:
        # The exact same string is measured and passed to the language model.
        return Message(text=self._text())

    def build_inspection(self) -> Message:
        import tiktoken

        text = self._text()
        count = len(tiktoken.get_encoding("cl100k_base").encode(text, disallowed_special=()))
        limit = max(0, int(self.preview_characters))
        preview = text[:limit] if limit else text
        omitted = len(text) - len(preview)
        truncation = (
            f"\n\n[… ekrandaki önizlemede {omitted:,} karakter kısaltıldı; modelin context'i kısaltılmadı.]"
            if omitted else ""
        )
        report = (
            f"## {self.label}\n\n"
            f"**Kaynak metni:** {count:,} token · {len(text):,} karakter\n\n"
            "Sayım: cl100k_base. Bu yalnızca kaynak metnidir; sistem talimatı, soru, sohbet geçmişi "
            "ve cevap dahil değildir. Gerçek modelin tokenizer'ı ve faturası farklı olabilir.\n\n"
            "### Modele verilen kaynak metni\n\n"
            f"{preview or '(İlgili kaynak bulunamadı.)'}{truncation}"
        )
        self.status = report
        return Message(text=report)
