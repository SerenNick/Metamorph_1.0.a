import wx
import random
from os import listdir
from os.path import isdir, join, isfile, exists
from configs import blackHall, PERMISSION
from icons import ICONS
from ctrls import SearchCtrl

class Tab1:
    def __init__(self, mainPanel, ui):
        self.prnt = mainPanel
        self.ui = ui
        self.sanitizing = False

        self.uniqItems = []
        self.uniqNames = []
        self.uniqNuwNames = []
        self.init_tab1()
        self.init_binds()
        self.init_icons()
        self.init_tool_tips()

    def init_tab1(self):
        tabSizer = wx.BoxSizer(wx.VERTICAL)
        self.prnt.SetSizer(tabSizer)
        pathSizer = wx.BoxSizer(wx.HORIZONTAL)
        self.input_path = SearchCtrl(self.prnt,val='Введите путь или выберите в дереве', enable=True)
        self.btn_refresh = wx.Button(self.prnt, label='⟳', style=wx.BU_EXACTFIT, size=(23, 23))

        pathSizer.Add(self.input_path, 1, wx.ALIGN_CENTER_VERTICAL, 0)
        pathSizer.Add(self.btn_refresh, 0, wx.ALIGN_CENTER_VERTICAL, 0)

        tabSizer.Add(pathSizer, 0, wx.EXPAND, 5)

        selectSizer = wx.BoxSizer(wx.HORIZONTAL)

        self.cb_filter = wx.CheckBox(self.prnt, label='Фильтр: ')
        self.input_filter = SearchCtrl(self.prnt, val='Фильтр по части имени...')
        select_txt = wx.StaticText(self.prnt, label='Показывать: ')
        self.cb_folder = wx.CheckBox(self.prnt, label='Папки')
        self.cb_file = wx.CheckBox(self.prnt, label='Файлы')
        self.cb_file.SetValue(True)
        line = wx.StaticLine(self.prnt, style=wx.LI_VERTICAL)
        self.btn_selectAll = wx.Button(self.prnt, label='Выбрать все')
        self.btn_clearAll = wx.Button(self.prnt, label='Снять выделения')
        selectSizer.Add(self.cb_filter, 0, wx.ALIGN_CENTER_VERTICAL, 5)
        selectSizer.Add(self.input_filter, 1, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 5)
        selectSizer.AddStretchSpacer(1)
        selectSizer.Add(select_txt, 0, wx.ALIGN_CENTER_VERTICAL | wx.LEFT, 5)
        selectSizer.Add(self.cb_folder, 0, wx.ALIGN_CENTER_VERTICAL | wx.LEFT, 5)
        selectSizer.Add(self.cb_file, 0, wx.ALIGN_CENTER_VERTICAL | wx.LEFT, 5)
        selectSizer.Add(line, 0, wx.EXPAND | wx.LEFT | wx.RIGHT, 5)
        selectSizer.Add(self.btn_selectAll, 0, wx.LEFT | wx.RIGHT, 5)
        selectSizer.Add(self.btn_clearAll, 0, wx.RIGHT, -1)
        tabSizer.Add(selectSizer, 0, wx.EXPAND, -1)

        self.splitter_v = wx.SplitterWindow(self.prnt, style=wx.SP_3D | wx.SP_LIVE_UPDATE)
        self.treeCtrl = wx.GenericDirCtrl(self.splitter_v, style=wx.DIRCTRL_DIR_ONLY)
        self.tree = self.treeCtrl.GetTreeCtrl()
        self.listView = wx.ListCtrl(self.splitter_v, style=wx.LC_LIST)
        self.splitter_v.SplitVertically(self.treeCtrl, self.listView)
        self.splitter_v.SetMinimumPaneSize(210)
        tabSizer.Add(self.splitter_v, 1, wx.EXPAND, -1)

    def init_tool_tips(self):
        self.cb_filter.SetToolTip('вкл/выкл фильтр по части имени')
        self.btn_refresh.SetToolTip('Обновить содержимое папки')
        self.cb_file.SetToolTip('Отображение файлов')
        self.cb_folder.SetToolTip('Отображение папок')
        self.btn_selectAll.SetToolTip('Выбирает все видимые элементы папки')
        self.btn_clearAll.SetToolTip('Полностью очищает список выбранных элементов')

    def init_icons(self):
        self.icons = ICONS()
        self.listView.AssignImageList(self.icons.imgList, wx.IMAGE_LIST_SMALL)

    def leftClick(self, event):
        pos = event.GetPosition()
        item, flags = self.tree.HitTest(pos)

        if flags & wx.TREE_HITTEST_ONITEMBUTTON:
            event.Skip()
            return

        if not item or not item.IsOk():
            event.Skip()
            return

        self.tree.SetFocusedItem(item)
        self.tree.SelectItem(item)

        if self.tree.IsExpanded(item):
            self.tree.Collapse(item)
        else:
            self.tree.Expand(item)

        path = self.treeCtrl.GetPath(item)
        self.input_path.SetValue(path)
        self.showContent(event)

    def set_tree_path(self, event):
        path = self.input_path.GetValue()
        self.treeCtrl.SetPath(path)
        self.showContent()

    def showContent(self, event=None, btn=None):
        self.listView.ClearAll()
        path = self.path_checker(btn)
        if not path:
            return

        items = self.listing(path)
        txt, files, folders = self.filtering(items, path)
        if not (txt or files or folders or items):
            return
        cb_file = self.cb_file.IsChecked()
        cb_folder = self.cb_folder.IsChecked()
        show, len_items = 0, 0

        if cb_folder:
            for item in folders:
                index = self.listView.InsertItem(self.listView.GetItemCount(), item)
                self.listView.SetItemImage(index, self.icons.iconIndex['folder'])
            show += len(folders)

        if cb_file:
            for item in files:
                index = self.listView.InsertItem(self.listView.GetItemCount(), item)
                self.listView.SetItemImage(index, self.icons.iconIndex['file'])
            show += len(files)

        if btn:
            return

        if not (cb_folder or cb_file):
            self.ui.sbSetup('y', 'Не выбран тип объекта для отображения')
        elif not txt:
            self.ui.sbSetup(None, f'Объектов в папке: {show} из {len(items)}')
        else:
            self.ui.sbSetup(None, f'Отсортировано {show} из {len(items)}')

    def filtering(self, items, path):
        if not items:
            return '', [], []

        items.sort(key=str.casefold)
        txt = ''
        it_files = []
        it_folders = []

        if self.cb_filter.IsChecked():
            txt = self.input_filter.GetValue().strip().lower()
            if txt:
                filtered = [name for name in items if txt in name.lower()]
            else:
                filtered = items
            items = filtered

        for item in items:
            item_path = join(path, item)
            if isdir(item_path):
                it_folders.append(item)
            elif isfile(item_path):
                it_files.append(item)


        return txt, it_files, it_folders

    def listing(self, path):
        try:
            items = listdir(path)
            if not items:
                self.ui.sbSetup('y', random.choice(blackHall))
                return ''
            return items

        except PermissionError:
            self.ui.sbSetup('y', random.choice(PERMISSION))
        except OSError as e:
            self.ui.sbSetup('r', f'Ошибка: {e.strerror} (код {e.winerror}): "{path}"')
        return ''

    def picker(self, event):
        path = self.path_checker()
        if not path:
            return

        idx = event.GetIndex()
        item_txt = self.listView.GetItemText(idx)

        if isfile(join(path, item_txt)):
            type = 1
        elif isdir(join(path, item_txt)):
            type = 2
        else:
            type = 0

        self.uniq_migration(item_txt, path, type, remove=True)

    def uniq_migration(self, item_txt, path, type, remove):
        existing = None
        full_name = join(path, item_txt)
        for i, data in enumerate(self.uniqItems):
            if data['fullName'] == full_name:
                existing = i
                break

        if existing is None:
            self.uniqItems.append({'fullName': full_name,
                                   'name': item_txt,
                                   'path': path,
                                   'newFullName': None,
                                   'type' : type
                                   })
            self.uniqNames.append(full_name.lower())
            index = len(self.uniqItems) - 1
            self.ui.bottom_list_ctrl.InsertItem(index, item_txt)
            self.ui.bottom_list_ctrl.SetItem(index, 2, path)
        elif remove:
            self.uniqNames.pop(existing)
            self.uniqItems.pop(existing)
            self.ui.bottom_list_ctrl.DeleteItem(existing)
        self.ui.tab2.refresh()
        self.ui.sbSetup(None, f' Выбрано объектов: {len(self.uniqItems)}')

    def selectAll(self, event):
        path = self.path_checker()
        if not path:
            return
        items = self.listing(path)
        txt, files, folders = self.filtering(items, path)
        cb_folder = self.cb_folder.IsChecked()
        cb_file = self.cb_file.IsChecked()
        if cb_folder:
            for item in folders:
                type = 2
                self.uniq_migration(item, path, type, remove=False)

        if cb_file:
            for item in files:
                type = 1
                self.uniq_migration(item, path, type, remove=False)

    def clearAll(self, event):
        self.uniqItems.clear()
        self.ui.bottom_list_ctrl.DeleteAllItems()
        self.ui.sbSetup(0, 'В ожидании чуда')
        event.Skip()

    def path_checker(self, event=None):
        path = self.input_path.GetValue().strip()
        try:
            if exists(path) or not path:
                return path
            elif not exists(path):
                self.ui.sbSetup('r', 'Путь не найден')
                self.listView.ClearAll()
                return
            elif isfile(path):
                self.ui.sbSetup('r', f'Это файл "{path}", а не папка')
                return
            else:
                self.ui.sbSetup(0, 'В ожидании чуда')
                return
        except PermissionError:
            self.ui.sbSetup('y', random.choice(PERMISSION))

    def filter_on(self, event):
        if self.cb_filter.IsChecked():
            self.input_filter.Enable()
        else:
            self.input_filter.Disable()
        self.showContent()

    def init_binds(self):
        self.tree.Bind(wx.EVT_LEFT_DOWN, self.leftClick)

        self.input_filter.Bind(wx.EVT_TEXT, self.showContent)

        self.input_path.Bind(wx.EVT_TEXT, self.showContent)
        self.input_path.Bind(wx.EVT_TEXT_ENTER, self.set_tree_path)

        self.btn_refresh.Bind(wx.EVT_BUTTON, self.showContent)

        self.listView.Bind(wx.EVT_LIST_ITEM_SELECTED, self.picker)

        self.cb_file.Bind(wx.EVT_CHECKBOX, self.showContent)
        self.cb_folder.Bind(wx.EVT_CHECKBOX, self.showContent)
        self.cb_filter.Bind(wx.EVT_CHECKBOX, self.filter_on)

        self.btn_clearAll.Bind(wx.EVT_BUTTON, self.clearAll)
        self.btn_selectAll.Bind(wx.EVT_BUTTON, self.selectAll)

#   big folder - thread show (part show)
#
#
#
#
