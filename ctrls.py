import wx
from os.path import join

class SearchCtrl(wx.SearchCtrl):
    def __init__(self, panel, val='', enable=False, *args, **kwargs):
        super().__init__(panel, *args, **kwargs, style=wx.TE_PROCESS_ENTER | wx.BORDER_SIMPLE)
        self.ShowCancelButton(True)
        self.ShowSearchButton(False)
        self.SetDescriptiveText(val)
        self.Enable(enable)

class BottomListCtrl(wx.ListCtrl):
    def __init__(self, panel, uniqItems, UniqNames, sbSetup, ui=None, *args, **kwargs):
        super().__init__(panel, *args, **kwargs, style=wx.LC_REPORT | wx.LC_HRULES | wx.LC_VRULES)
        self.ui = ui
        self.AppendColumn('Исходное имя', width=200)
        self.AppendColumn('Новое имя', width=200)
        self.AppendColumn('Путь', width=250)
        self.AppendColumn('Валидность')
        self.uniqItems = uniqItems
        self.uniqNames = UniqNames
        self.sbSetup = sbSetup

        self.Bind(wx.EVT_LIST_INSERT_ITEM, self.autosize_columns)
        self.Bind(wx.EVT_LIST_DELETE_ITEM, self.autosize_columns)
        self.Bind(wx.EVT_LIST_ITEM_RIGHT_CLICK, self.item_remove)

    def autosize_columns(self, event):
        self.SetColumnWidth(3, wx.LIST_AUTOSIZE_USEHEADER)

    def item_remove(self, event):
        idx = event.GetIndex()
        name = self.GetItemText(idx, 0)
        path = self.GetItemText(idx, 2)
        full_name = join(path, name)
        for i, data in enumerate(self.uniqItems):
            if data['fullName'] == full_name:
                self.uniqNames.pop(i)
                self.uniqItems.pop(i)
                self.DeleteItem(i)
                break

        if self.ui and hasattr(self.ui, 'tab2'):
            self.ui.tab2.refresh()
        self.sbSetup(None, f' Выбрано объектов: {len(self.uniqItems)}')

class StaticBox(wx.StaticBox):
    def __init__(self, panel, *args, tool='', **kwargs):
        super().__init__(panel, *args, **kwargs)
        if tool:
            self.SetToolTip(tool)

    def set_tooltip_recursive(self, tip):
        self.SetToolTip(tip)
        for child in self.GetChildren():
            _apply_tooltip(child, tip)

def _apply_tooltip(win, tip):
    win.SetToolTip(tip)
    for child in win.GetChildren():
        _apply_tooltip(child, tip)

#   BottomListCtrl - adds - left click
#   BottomListCtrl - dels - right click