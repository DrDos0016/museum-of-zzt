from urllib.parse import unquote

from django.db import models
from django.template.defaultfilters import slugify
from django.urls import reverse

from museum_site.core.sorters import Scroll_Sorter
from museum_site.models.base import BaseModel
from museum_site.models.file import File
from museum_site.querysets.base import Base_Queryset


class Scroll(BaseModel):
    model_name = "Scroll"
    supported_views = ["list"]
    guide_word_values = {"id": "pk", "title": "title", "file": "zfile"}
    sorter = Scroll_Sorter
    table_fields = ["#", "Title", "File", "Source"]
    cell_list = ["pk", "title", "zfile", "source"]

    # Database
    objects = Base_Queryset.as_manager()

    # Constants
    SCROLL_TOP = """```
╞╤═════════════════════════════════════════════╤╡
 │                  Scroll ###                 │
 ╞═════════════════════════════════════════════╡
 │    •    •    •    •    •    •    •    •    •│"""

    SCROLL_BOTTOM = """\n │    •    •    •    •    •    •    •    •    •│
╞╧═════════════════════════════════════════════╧╡```"""

    # Fields
    title = models.CharField(max_length=160)
    source = models.CharField(max_length=160, help_text="Will truncate leading https://museumofzzt.com on save")
    content = models.TextField(
        default="",
        help_text="Lines starting with @ will be skipped. Initial whitespace is trimmed by DB, so an extra @ line is a fix."
    )
    zfile = models.ForeignKey("File", on_delete=models.SET_NULL, blank=True, null=True, help_text="Will try to use key in source URL if blank")
    supports_twitch_redeem = models.BooleanField(default=True, help_text="If the scroll can be read via Twitch redeem")
    credit = models.CharField(max_length=128, blank=True, default="")

    class Meta:
        ordering = ["-id"]

    def __str__(self):
        return "Scroll #{} ID:{}".format(self.pk, self.id)

    def get_absolute_url(self):
        return reverse("scroll_view", kwargs={"pk":self.pk, "slug":slugify(self.title)})

    def preview_url(self):
        return ""

    def lines(self):
        return self.content.split("\n")

    def render_for_discord(self):
        lines = self.lines()

        output = self.SCROLL_TOP.replace("###", ("000"+str(self.pk))[-3:])
        for line in lines:
            line = line.replace("\r", "")
            line = line.replace("\n", "")
            if line and line[0] == "@":
                continue
            output += "\n │  " + (line + " " * 42)[:42] + " │ "
        output += self.SCROLL_BOTTOM

        return output

    def content_as_text(self):
        raw = self.content
        lines = raw.split("\n")
        output = []
        for line in lines:
            if line.startswith("@"):
                continue
            output.append(line)
        return "\n".join(output)

    def content_as_meta_desc(self):
        raw = self.content
        lines = raw.split("\n")
        output = []
        for line in lines:
            if line.startswith("@"):
                continue
            if line.strip():
                output.append(line + " | ")
        if output[-1].endswith(" | "):
            output[-1] = output[-1][:-3]
        output = "".join(output)
        if len(output) > 200:
            output = output[:197] + "..."
        return output


    def save(self, *args, **kwargs):
        if self.source.startswith("https://museumofzzt.com"):
            self.source = self.source.replace("https://museumofzzt.com", "")
        if "#" in self.source:
            (src, coords) = self.source.split("#", maxsplit=1)
            raw_coords = coords.split(",")
            self.source = src + "#" + raw_coords[0] + "," + raw_coords[1]
        if self.source.startswith("/file/view/") and self.zfile_id == None:
            key = unquote(self.source[11:].split("/")[0])
            self.zfile = File.objects.filter(key=key).first()

        super().save(*args, **kwargs)

    def context_list(self):
        context = self.context_universal()
        context["cells"] = []

        for field_name in self.cell_list:
            cell_fields = self.get_field(field_name, view="list")
            context["cells"].append(cell_fields)
        return context

    def get_field_pk(self, view="list"):
        return {"label": "", "value": "<a href='{}'>{}</a>".format(self.get_absolute_url(), self.pk), "safe": True}

    def get_field_title(self, view="list"):
        return {"label": "", "value": "<a href='{}'>{}</a>".format(self.get_absolute_url(), self.title), "safe": True}

    def get_field_zfile(self, view="list"):
        if self.zfile:
            return {"label": "", "value": "<a href='{}'>{}</a>".format(self.zfile.get_absolute_url(), self.zfile.title), "safe": True}
        if self.source.startswith("http"):
            return {"label": "", "value": "<a href='{}' target='_blank'><i>Non-Museum Hosted</i></a>".format(self.source), "safe": True}
        return {"label": "", "value": "<i>Unknown</i>", "safe": True}

    def get_field_source(self, view="list"):
        return {"label": "", "value": "<a href='{}'>{}</a>".format(self.source, "Source"), "safe": True}

    def get_guideword_zfile(self):
        if self.zfile:
            return self.zfile.title
        else:
            return "- No file -"

    def get_author_list(self):
        if self.zfile:
            return self.zfile.related_list("authors")
        else:
            return ""
