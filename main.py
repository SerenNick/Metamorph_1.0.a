""" -*- coding: utf-8 -*- """
""" -*- Python v.3.13 -*- """
"""by Fat Sparrow"""

import wx
from tab1 import Tab1
from tab2 import Tab2
from icons import ICONS
from ctrls import BottomListCtrl
from configs import Configs, RGB


class UI(wx.Frame):
    def __init__(self):
        super().__init__(None, id=wx.ID_ANY, name='MainWindow', title='Metamorph')
        self.init_tabs()
        self.init_configs()
        self.init_icons()
        self.init_tool_tips()

    def init_tabs(self):
        self.SetMinSize((700, 450))
        self.winPanel = wx.Panel(self)
        self.winSizer = wx.BoxSizer(wx.VERTICAL)
        self.winPanel.SetSizer(self.winSizer)

        self.winSplitter = wx.SplitterWindow(self.winPanel, style=wx.SP_3D | wx.SP_LIVE_UPDATE)
        self.winSplitter.SetMinimumPaneSize(240)
        self.winSizer.Add(self.winSplitter, 1, wx.ALL | wx.EXPAND, 1)

        tabsHolder = wx.Notebook(self.winSplitter)
        tab1 = wx.Panel(tabsHolder)
        self.tab1 = Tab1(tab1, self)
        tabsHolder.AddPage(tab1, 'Выбор файлов')

        bottomPanel = wx.Panel(self.winSplitter)
        bottomSizer = wx.BoxSizer(wx.VERTICAL)
        bottomPanel.SetSizer(bottomSizer)
        self.bottom_list_ctrl = BottomListCtrl(bottomPanel,
                                               self.tab1.uniqItems, self.tab1.uniqNames,
                                               self.sbSetup, self)
        bottomSizer.Add(self.bottom_list_ctrl, 1, wx.LEFT | wx.RIGHT | wx.BOTTOM | wx.EXPAND, 3)
        self.winSplitter.SplitHorizontally(tabsHolder, bottomPanel)

        tab2 = wx.Panel(tabsHolder)
        self.tab2 = Tab2(tab2, self)
        tabsHolder.AddPage(tab2, 'Изменения')

        tab3 = wx.Panel(tabsHolder)
        self.init_tab3(tab3)
        tabsHolder.AddPage(tab3, 'Logs')

        self.sb = wx.StatusBar(self.winPanel)
        self.sb.SetStatusText('В ожидании чуда')
        self.winSizer.Add(self.sb, 0, wx.EXPAND | wx.LEFT, 2)

    def init_tab3(self, tab):
        tabSizer = wx.BoxSizer(wx.VERTICAL)
        tab.SetSizer(tabSizer)

    def init_icons(self):
        self.icons = ICONS()
        headIcon = wx.Icon(self.icons.iconMap['logo'])
        self.SetIcon(headIcon)

    def init_configs(self):
        Configs(self)

    def sbSetup(self, color, msg):
        if not color:
            self.sb.SetBackgroundColour(wx.NullColour)
        else:
            self.sb.SetBackgroundColour(wx.Colour(RGB[color]))
        if msg:
            self.sb.SetStatusText(msg)
        self.sb.Refresh()

    def init_tool_tips(self):
        self.bottom_list_ctrl.SetToolTip('Окно выбранных элементов')

def main():
    app = wx.App()
    frame = UI()
    frame.Show()
    app.MainLoop()

if __name__ == "__main__":
    main()

# Кнопка "обновить папку"
# Авто-ширина столбцов bottom_list_ctrl
# тултипы - вкл/откл
# справка