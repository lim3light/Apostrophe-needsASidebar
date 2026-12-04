# This program is free software: you can redistribute it and/or modify it
# under the terms of the GNU General Public License version 3, as published
# by the Free Software Foundation.
#
# This program is distributed in the hope that it will be useful, but
# WITHOUT ANY WARRANTY; without even the implied warranties of
# MERCHANTABILITY, SATISFACTORY QUALITY, or FITNESS FOR A PARTICULAR
# PURPOSE.  See the GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License along
# with this program.  If not, see <http://www.gnu.org/licenses/>.
# END LICENSE
"""Folder sidebar: a lazily-loaded tree of folders and markdown files."""

from gettext import gettext as _

import gi

gi.require_version('Gtk', '4.0')
from gi.repository import Adw, Gio, GLib, GObject, Gtk, Pango

MARKDOWN_SUFFIXES = (".md", ".markdown")


def _is_dir(info):
    return info.get_file_type() == Gio.FileType.DIRECTORY


def _keep(info, *_args):
    name = info.get_name()
    if name.startswith("."):
        return False
    return _is_dir(info) or name.lower().endswith(MARKDOWN_SUFFIXES)


def _order(a, b, *_args):
    """Folders first, then case-insensitive name."""
    key_a = (not _is_dir(a), a.get_name().lower())
    key_b = (not _is_dir(b), b.get_name().lower())
    return (key_a > key_b) - (key_a < key_b)


class ApostropheSidebar(Adw.Bin):

    __gtype_name__ = "ApostropheSidebar"

    __gsignals__ = {
        "file-activated": (GObject.SignalFlags.RUN_LAST, None, (Gio.File,)),
    }

    folder = GObject.Property(type=Gio.File, default=None)
    _syncing = False

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.title = Adw.WindowTitle(title=_("Files"))

        open_button = Gtk.Button(icon_name="folder-open-symbolic",
                                 tooltip_text=_("Open Folder"))
        open_button.connect("clicked", self.choose_folder)

        header = Adw.HeaderBar(title_widget=self.title,
                               show_end_title_buttons=False)
        header.pack_start(open_button)

        self.list_view = Gtk.ListView(factory=self._make_factory())
        self.list_view.add_css_class("navigation-sidebar")

        empty = Adw.StatusPage(icon_name="folder-symbolic",
                               title=_("No Folder Open"))
        empty.add_css_class("compact")
        empty_button = Gtk.Button(label=_("Open Folder"), halign=Gtk.Align.CENTER)
        empty_button.add_css_class("pill")
        empty_button.connect("clicked", self.choose_folder)
        empty.set_child(empty_button)

        self.stack = Gtk.Stack()
        self.stack.add_named(empty, "empty")
        self.stack.add_named(Gtk.ScrolledWindow(child=self.list_view,
                                                hscrollbar_policy=Gtk.PolicyType.NEVER),
                             "tree")

        view = Adw.ToolbarView(content=self.stack)
        view.add_top_bar(header)
        self.set_child(view)

    def set_folder(self, folder):
        self.folder = folder
        if folder is None:
            self.stack.set_visible_child_name("empty")
            self.title.set_title(_("Files"))
            self.title.set_subtitle("")
            return

        self.title.set_title(folder.get_basename())
        self.title.set_subtitle(folder.get_path() or folder.get_uri())
        tree = Gtk.TreeListModel.new(self._dir_model(folder), False, False,
                                     self._child_model)
        selection = Gtk.SingleSelection(model=tree, autoselect=False,
                                        can_unselect=True)
        selection.connect("notify::selected-item", self._on_selected)
        self.list_view.set_model(selection)
        self.stack.set_visible_child_name("tree")

    def choose_folder(self, *_args):
        dialog = Gtk.FileDialog(title=_("Open Folder"), modal=True)
        if self.folder:
            dialog.set_initial_folder(self.folder)
        dialog.select_folder(self.get_root(), None, self._on_folder_chosen)

    def _on_folder_chosen(self, dialog, result):
        try:
            folder = dialog.select_folder_finish(result)
        except GLib.Error:
            return  # cancelled
        self.set_folder(folder)

    def _dir_model(self, folder):
        listing = Gtk.DirectoryList(file=folder,
                                    attributes="standard::name,standard::type")
        filtered = Gtk.FilterListModel(model=listing,
                                       filter=Gtk.CustomFilter.new(_keep))
        return Gtk.SortListModel(model=filtered,
                                 sorter=Gtk.CustomSorter.new(_order))

    def _child_model(self, info, *_args):
        if not _is_dir(info):
            return None
        return self._dir_model(info.get_attribute_object("standard::file"))

    def _make_factory(self):
        factory = Gtk.SignalListItemFactory()

        def setup(_factory, item):
            icon = Gtk.Image()
            label = Gtk.Label(xalign=0, ellipsize=Pango.EllipsizeMode.END)
            box = Gtk.Box(spacing=6)
            box.append(icon)
            box.append(label)
            item.set_child(Gtk.TreeExpander(child=box))

        def bind(_factory, item):
            row = item.get_item()
            expander = item.get_child()
            expander.set_list_row(row)
            info = row.get_item()
            box = expander.get_child()
            box.get_first_child().set_from_icon_name(
                "folder-symbolic" if _is_dir(info) else "text-x-generic-symbolic")
            box.get_last_child().set_text(info.get_name())

        factory.connect("setup", setup)
        factory.connect("bind", bind)
        return factory

    def select_file(self, file):
        """Highlight the row of `file` if visible, otherwise clear the highlight."""
        selection = self.list_view.get_model()
        if selection is None:
            return
        self._syncing = True  # programmatic change: don't emit file-activated
        try:
            for position in range(selection.get_n_items()):
                info = selection.get_item(position).get_item()
                if file and file.equal(info.get_attribute_object("standard::file")):
                    selection.set_selected(position)
                    return
            selection.unselect_all()
        finally:
            self._syncing = False

    def _on_selected(self, selection, _pspec):
        row = selection.get_selected_item()
        if row is None or self._syncing:
            return
        info = row.get_item()
        if _is_dir(info):
            row.set_expanded(not row.get_expanded())
            selection.unselect_all()  # so the same folder can be toggled again
        else:
            self.emit("file-activated", info.get_attribute_object("standard::file"))
