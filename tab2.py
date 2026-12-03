import time

import wx
import re
from os import rename
from os.path import splitext, join, isfile, isdir, basename, exists
from collections import Counter
from configs import RGB, BLACK_LIST_NAME_SYMBOLS


class Tab2:
    def __init__(self, mainPanel, ui):
        self.prnt = mainPanel
        self.ui = ui
        self.uniqItems = self.ui.tab1.uniqItems
        self.uniqNames = self.ui.tab1.uniqNames
        self.registry_pos = None
        self.sanitizing = False
        self.where_add_pos = 0
        self.where_del_pos = 0
        self.init_tab2()
        self.init_binds()
        self.init_tool_tips()
        self.switcher()


    def init_tab2(self):
        tabSizer = wx.BoxSizer(wx.VERTICAL)
        upperSizer = wx.BoxSizer(wx.HORIZONTAL)

        """ ВЫБОР ДЕЙСТВИЯ - колонка "Процесс" """
        actionSizer = wx.StaticBoxSizer(wx.StaticBox(self.prnt, wx.ID_ANY, u'Процесс'), wx.VERTICAL)
        self.rb_add = wx.RadioButton(actionSizer.GetStaticBox(), wx.ID_ANY, u"Добавить", style=wx.RB_GROUP)
        self.rb_del = wx.RadioButton(actionSizer.GetStaticBox(), wx.ID_ANY, u"Удалить")
        self.rb_change = wx.RadioButton(actionSizer.GetStaticBox(), wx.ID_ANY, u"Заменить")
        actionSizer.Add(self.rb_add, 0, wx.BOTTOM | wx.EXPAND | wx.TOP, 5)
        actionSizer.Add(self.rb_del, 0, wx.BOTTOM | wx.EXPAND | wx.TOP, 6)
        actionSizer.Add(self.rb_change, 0, wx.BOTTOM | wx.EXPAND | wx.TOP, 7)

        """ВЫБОР ПОЗИЦИИ"""
        posSizer = wx.StaticBoxSizer(wx.StaticBox(self.prnt, wx.ID_ANY, u"Позиция"), wx.VERTICAL)
        """Для добавления"""
        inPosSizerAdd = wx.BoxSizer(wx.HORIZONTAL)
        self.combo_where_add = wx.ComboBox(posSizer.GetStaticBox(), wx.ID_ANY,
                                           choices=[u"В начале", u"В конце", u"Позиция"],
                                           style=wx.CB_DROPDOWN | wx.CB_READONLY)
        self.combo_where_add.SetSelection(0)
        self.spin_where_add = wx.SpinCtrl(posSizer.GetStaticBox(), wx.ID_ANY,
                                          value='', min=0, max=999)
        self.spin_where_add.Disable()
        inPosSizerAdd.Add(self.combo_where_add, 1, wx.EXPAND | wx.BOTTOM, 1)
        inPosSizerAdd.Add(self.spin_where_add, 0, 0, 0)
        posSizer.Add(inPosSizerAdd, 1, wx.EXPAND | wx.BOTTOM, 5)
        """Для удаления"""
        inPosSizerDel = wx.BoxSizer(wx.HORIZONTAL)
        self.combo_where_del = wx.ComboBox(posSizer.GetStaticBox(), wx.ID_ANY,
                                           choices=[u"В начале", u"В конце", u"Позиция справа", "Позиция слева"],
                                           style=wx.CB_DROPDOWN | wx.CB_READONLY)
        self.combo_where_del.SetSelection(0)
        self.spin_where_del = wx.SpinCtrl(posSizer.GetStaticBox(), wx.ID_ANY,
                                          value='', min=0, max=999)

        inPosSizerDel.Add(self.combo_where_del, 0, 0, 0)
        inPosSizerDel.Add(self.spin_where_del, 0, 0, 0)
        posSizer.Add(inPosSizerDel, 0, wx.BOTTOM, 5)
        """Для замены"""
        self.txt_what_change = wx.TextCtrl(posSizer.GetStaticBox(), wx.ID_ANY, '')
        posSizer.Add(self.txt_what_change, 0, wx.EXPAND, 0)

        """АРГУМЕНТЫ"""
        argsSizer = wx.StaticBoxSizer(wx.StaticBox(self.prnt, wx.ID_ANY, u"Аргументы"), wx.VERTICAL)
        """Для добавления"""
        argsAddSizer = wx.BoxSizer(wx.HORIZONTAL)
        self.cb_add_spin1 = wx.CheckBox(argsSizer.GetStaticBox(), wx.ID_ANY, "")
        self.spin_add1 = wx.SpinCtrl(argsSizer.GetStaticBox(), wx.ID_ANY, "0", min=0, max=100)
        self.spin_add1.Disable()
        self.text_args1 = wx.TextCtrl(argsSizer.GetStaticBox(), wx.ID_ANY, "")
        self.cb_add_spin2 = wx.CheckBox(argsSizer.GetStaticBox(), wx.ID_ANY, "")
        self.spin_add2 = wx.SpinCtrl(argsSizer.GetStaticBox(), wx.ID_ANY, "0", min=0, max=100)
        self.spin_add2.Disable()
        self.text_args2 = wx.TextCtrl(argsSizer.GetStaticBox(), wx.ID_ANY, "")

        argsAddSizer.Add(self.cb_add_spin1, 0, wx.EXPAND | wx.LEFT | wx.RIGHT, 2)
        argsAddSizer.Add(self.spin_add1, 0, wx.RIGHT, 2)
        argsAddSizer.Add(self.text_args1, 1, 0, 0)
        argsAddSizer.Add(self.cb_add_spin2, 0, wx.EXPAND | wx.LEFT | wx.RIGHT, 2)
        argsAddSizer.Add(self.spin_add2, 0, wx.RIGHT, 2)
        argsAddSizer.Add(self.text_args2, 1, 0, 0)

        """Для удаления"""
        self.spin_del = wx.SpinCtrl(argsSizer.GetStaticBox(), wx.ID_ANY, "0", min=0, max=100)
        """Для замены"""
        self.txt_args_change = wx.TextCtrl(argsSizer.GetStaticBox(), wx.ID_ANY, "")
        """Регистр"""
        registrySizer = wx.StaticBoxSizer(wx.StaticBox(argsSizer.GetStaticBox(), wx.ID_ANY, u"Регистр"), wx.VERTICAL)
        self.combo_registry = wx.ComboBox(registrySizer.GetStaticBox(), wx.ID_ANY,
                                          choices=["", u"ЗАГЛАВНЫЕ", u"строчные", u"С заглавной"],
                                          style=wx.CB_DROPDOWN | wx.CB_READONLY)
        registrySizer.Add(self.combo_registry, 0, 0, 0)

        argsSizer.Add(argsAddSizer, 0, wx.BOTTOM | wx.EXPAND, 5)
        argsSizer.Add(self.spin_del, 0, wx.BOTTOM, 5)
        argsSizer.Add(self.txt_args_change, 0, wx.EXPAND | wx.TOP, 1)
        argsSizer.Add(registrySizer, 0, wx.ALIGN_RIGHT | wx.TOP, 5)

        upperSizer.Add(actionSizer, 0, wx.ALL, 5)
        upperSizer.Add(posSizer, 0, wx.ALL, 5)
        upperSizer.Add(argsSizer, 1, wx.ALL, 5)

        sl = wx.StaticLine(self.prnt)

        self.btn_start = wx.Button(self.prnt, wx.ID_ANY, u"Старт")
        self.btn_cancel = wx.Button(self.prnt, wx.ID_ANY, u"Отмена")

        tabSizer.Add(upperSizer, 1, wx.EXPAND | wx.ALL, 0)
        tabSizer.Add(sl, 0, wx.EXPAND, 0)
        tabSizer.Add(self.btn_start, 0, 0, 0)
        tabSizer.Add(self.btn_cancel, 0, 0, 0)

        self.prnt.SetSizer(tabSizer)

    def switcher(self, event=None):
        widgets = {
            'adders'  : {self.combo_where_add, self.spin_where_add,
                         self.cb_add_spin1, self.spin_add1, self.text_args1,
                         self.cb_add_spin2, self.spin_add2, self.text_args2},
            'deleters': {self.combo_where_del, self.spin_where_del, self.spin_del},
            'changers': {self.txt_what_change, self.txt_args_change},
        }
        if self.rb_add.Value:
            activate = widgets['adders']
        elif self.rb_del.Value:
            activate = widgets['deleters']
        elif self.rb_change.Value:
            activate = widgets['changers']
        else:
            activate = set()

        managed = set().union(*widgets.values())
        for ctrl in managed:
            ctrl.Enable(ctrl in activate)

        if self.rb_add.Value:
            self.combo_spin_add_switch()
        elif self.rb_del.Value:
            self.combo_spin_del_switch()
        elif self.rb_change.Value:
            self.pre_view_change()

    def combo_spin_add_switch(self, event=None):
        self.where_add_pos = self.combo_where_add.GetSelection()
        self.spin_where_add.Enable(self.where_add_pos == 2)
        self.spin_add_switch()

    def spin_add_switch(self, event=None):
        pairs = ((self.cb_add_spin1, self.spin_add1),
                 (self.cb_add_spin2, self.spin_add2))
        for cb, spin in pairs:
            spin.Enable(cb.IsChecked())
        self.pre_view_add()

    def combo_spin_del_switch(self, event=None):
        self.where_del_pos = self.combo_where_del.GetSelection()
        self.spin_where_del.Enable(self.where_del_pos in (2, 3))
        self.pre_view_del(event)

    def pre_view_add(self, event=None):
        self.unaccepteble = False
        spin1_on = self.cb_add_spin1.IsChecked()
        spin2_on = self.cb_add_spin2.IsChecked()

        spin1 = self.spin_add1.GetValue() if spin1_on else None
        spin2 = self.spin_add2.GetValue() if spin2_on else None

        txt1 = self.text_args1.GetValue()
        txt2 = self.text_args2.GetValue()

        for i, data in enumerate(self.uniqItems):
            num1 = str(spin1).zfill(2) if spin1_on else ''
            num2 = str(spin2).zfill(2) if spin2_on else ''
            sum_txt = num1 + txt1 + num2 + txt2

            if self.where_add_pos == 0: # в начале
                new_name = sum_txt + data['name']
                if self.registry_pos:
                    name, ending = splitext(new_name)
                    new_name = self.registry(name) + ending
                display_name = new_name

            elif self.where_add_pos == 1: # в конце
                name, ending = splitext(data['name'])
                new_name = name + sum_txt
                if self.registry_pos:
                    new_name = self.registry(new_name)
                display_name = new_name + ending

            else: # на позиции
                pos = self.spin_where_add.GetValue()
                name, ending = splitext(data['name'])
                new_name = name[:pos] + sum_txt + name[pos:]
                if self.registry_pos:
                    new_name = self.registry(new_name)
                display_name = new_name + ending
            new_full_name = join(data['path'], display_name)

            self.uniqItems[i]['newFullName'] = new_full_name
            self.ui.bottom_list_ctrl.SetItem(i, 1, display_name)

            if spin1_on:
                spin1 += 1
            if spin2_on:
                spin2 += 1

        self.btn_cancel.Disable()
        self.unacceptable_items()

    def pre_view_change(self, event=None):
        what = self.txt_what_change.GetValue()
        to = self.txt_args_change.GetValue()

        pattern = re.compile(re.escape(what), re.IGNORECASE) if what else None

        for i, data in enumerate(self.uniqItems):
            name, ending = splitext(data['name'])

            if pattern:
                new_name = pattern.sub(lambda m: to, name)
            else:
                new_name = name

            if self.registry_pos:
                new_name = self.registry(new_name)

            display_name = new_name + ending
            new_full_name = join(data['path'], display_name)

            self.uniqItems[i]['newFullName'] = new_full_name
            self.ui.bottom_list_ctrl.SetItem(i, 1, display_name)
        self.btn_cancel.Disable()
        self.unacceptable_items()

    def unacceptable_items(self):
        names = [item.get('newFullName', '').lower() for item in self.uniqItems]
        counts = Counter(n for n in names if n)
        fall = None
        for i, name in enumerate(names):
            if name and counts[name] > 1:
                self.ui.bottom_list_ctrl.SetItemBackgroundColour(i, wx.Colour(RGB['r']))
                self.ui.bottom_list_ctrl.SetItem(i, 3, 'Дубликат')
                fall = True
            elif exists(name) and name.lower() not in self.uniqNames:
                self.ui.bottom_list_ctrl.SetItemBackgroundColour(i, wx.Colour(RGB['r']))
                self.ui.bottom_list_ctrl.SetItem(i, 3, 'Уже существует')
                fall = True
            else:
                self.ui.bottom_list_ctrl.SetItemBackgroundColour(i, wx.Colour(RGB['g']))
                self.ui.bottom_list_ctrl.SetItem(i, 3, '')
        if not fall:
            self.btn_start.Enable()
        else:
            self.btn_start.Disable()

    def get_registry_pos(self, event):
        self.registry_pos = self.combo_registry.GetSelection()
        if self.registry_pos == 0:
            self.registry_pos = None
        self.switcher(event)

    def pre_view_del(self, event=None):
        num_del = self.spin_del.GetValue()
        if self.where_del_pos == 0: # в начале
            for i, data in enumerate(self.uniqItems):
                name, ending = splitext(data['name'])
                new_name = name[num_del:]
                if self.registry_pos:
                    new_name = self.registry(new_name)
                display_name = new_name + ending
                new_full_name = join(data['path'], display_name)
                self.uniqItems[i]['newFullName'] = new_full_name
                self.ui.bottom_list_ctrl.SetItem(i, 1, display_name)

        elif self.where_del_pos == 1: # в конце
            for i, data in enumerate(self.uniqItems):
                name, ending = splitext(data['name'])
                if num_del > 0:
                    new_name = name[:-num_del]
                else:
                    new_name = name
                if self.registry_pos:
                    new_name = self.registry(new_name)
                display_name = new_name + ending
                new_full_name = join(data['path'], display_name)
                self.uniqItems[i]['newFullName'] = new_full_name
                self.ui.bottom_list_ctrl.SetItem(i, 1, display_name)

        elif self.where_del_pos == 2: # позиция справа
            pos = self.spin_where_del.GetValue()
            for i, data in enumerate(self.uniqItems):
                name, ending = splitext(data['name'])
                begin = name[:pos]
                end = name[pos:]
                new_name = begin + end[num_del:]
                if self.registry_pos:
                    new_name = self.registry(new_name)
                display_name = new_name + ending
                new_full_name = join(data['path'], display_name)
                self.uniqItems[i]['newFullName'] = new_full_name
                self.ui.bottom_list_ctrl.SetItem(i, 1, display_name)

        elif self.where_del_pos == 3: # позиция слева
            pos = self.spin_where_del.GetValue()
            for i, data in enumerate(self.uniqItems):
                name, ending = splitext(data['name'])
                if num_del > 0:
                    begin = name[:pos]
                    end = name[pos:]
                    new_name = begin[:-num_del] + end
                else:
                    new_name = name
                if self.registry_pos:
                    new_name = self.registry(new_name)
                display_name = new_name + ending
                new_full_name = join(data['path'], display_name)
                self.uniqItems[i]['newFullName'] = new_full_name
                self.ui.bottom_list_ctrl.SetItem(i, 1, display_name)
        self.btn_cancel.Disable()
        self.unacceptable_items()

    def registry(self, name):
        if self.registry_pos == 1:
            name = name.upper()
        elif self.registry_pos == 2:
            name = name.lower()
        elif self.registry_pos == 3:
            name = name.capitalize()
        return name

    def symbol_checker(self, event):
        if self.sanitizing:
            event.Skip()
            return
        widget = event.GetEventObject()
        txt = widget.GetValue()
        clean_txt = ''.join(i for i in txt if i not in BLACK_LIST_NAME_SYMBOLS)

        if clean_txt != txt:
            self.sanitizing = True
            try:
                widget.SetValue(clean_txt)
                widget.SetInsertionPointEnd()
                self.ui.sbSetup('y', 'Недопустимые символы для имени: \\ / : * ? " < > |')
            finally:
                self.sanitizing = False
        else:
            self.ui.sbSetup(None, ' ')
        event.Skip()

    def refresh(self, event=None):
        self.switcher()

    def on_start(self, event):
        counter = 0
        total = len(self.uniqItems)
        self.btn_start.Disable()
        for i, data in enumerate(self.uniqItems):
            try:
                rename(data['fullName'], data['newFullName'])
                counter += 1
                self.ui.bottom_list_ctrl.SetItemBackgroundColour(i, wx.Colour(RGB['dg']))
                self.ui.bottom_list_ctrl.SetItem(i, 3, '')
                self.ui.sbSetup(None, f'Переименовано: {counter} из {total}')
            except Exception as e:
                print(e)
                self.ui.bottom_list_ctrl.SetItem(i, 3, f'{e}')
                self.ui.bottom_list_ctrl.SetItemBackgroundColour(i, wx.Colour(RGB['r']))
                continue
        self.uniqNames = [it['fullName'].lower() for it in self.uniqItems]
        self.btn_cancel.Enable()
        self.ui.tab1.showContent(btn=True)

    def on_cancel(self, event):
        counter = 0
        total = len(self.uniqItems)
        self.btn_cancel.Disable()
        for i, data in enumerate(self.uniqItems):
            try:
                rename(data['newFullName'], data['fullName'])
                counter += 1
                self.ui.bottom_list_ctrl.SetItem(i, 3, '')
                self.ui.bottom_list_ctrl.SetItemBackgroundColour(i, wx.Colour(RGB['dg']))
                self.ui.sbSetup(None, f'Переименовано до исходников: {counter} из {total}')
            except Exception as e:
                print(e)
                self.ui.bottom_list_ctrl.SetItem(i, 3, f'{e}')
                self.ui.bottom_list_ctrl.SetItemBackgroundColour(i, wx.Colour(RGB['r']))
                continue
        self.btn_start.Enable()
        self.ui.tab1.showContent(btn=True)

    def init_tool_tips(self):
        self.rb_add.SetToolTip('Дополнить имени')
        self.combo_where_add.SetToolTip('В каком месте дополнить')
        self.spin_where_add.SetToolTip('После какого символа дополнять')
        self.spin_where_add.SetToolTip('После какого символа удалять')
        self.cb_add_spin1.SetToolTip('Вкл/выкл нумерации (00-999)')
        self.cb_add_spin2.SetToolTip('Вкл/выкл нумерации (00-999)')
        self.spin_add1.SetToolTip('max 999')
        self.spin_add2.SetToolTip('max 999')
        self.text_args1.SetToolTip('Текст для добавления (недопустимы символы: \\ / : * ? " < > |)')
        self.text_args2.SetToolTip('Текст для добавления (недопустимы символы: \\ / : * ? " < > |)')

        self.rb_del.SetToolTip('Удалить часть имени')
        self.combo_where_del.SetToolTip('В каком месте удалить')
        self.spin_del.SetToolTip('Какое кол-во символов удалить')

        self.rb_change.SetToolTip('Заменить часть имени')
        self.txt_what_change.SetToolTip('Что заменить')
        self.txt_args_change.SetToolTip('На что заменить')

        self.combo_registry.SetToolTip('Шаблон написания имени')

        self.btn_start.SetToolTip('Начать переименовывание')
        self.btn_cancel.SetToolTip('Вернуть исходные имена')

    def init_binds(self):
        self.prnt.Bind(wx.EVT_RADIOBUTTON, self.switcher)
        """Для добавления"""
        self.combo_where_add.Bind(wx.EVT_COMBOBOX, self.combo_spin_add_switch)
        self.spin_where_add.Bind(wx.EVT_SPINCTRL, self.pre_view_add)
        self.cb_add_spin1.Bind(wx.EVT_CHECKBOX, self.spin_add_switch)
        self.cb_add_spin2.Bind(wx.EVT_CHECKBOX, self.spin_add_switch)
        self.spin_add1.Bind(wx.EVT_SPINCTRL, self.pre_view_add)
        self.spin_add1.Bind(wx.EVT_TEXT, self.pre_view_add)
        self.spin_add2.Bind(wx.EVT_SPINCTRL, self.pre_view_add)
        self.spin_add2.Bind(wx.EVT_TEXT, self.pre_view_add)
        self.text_args1.Bind(wx.EVT_TEXT, self.pre_view_add)
        self.text_args1.Bind(wx.EVT_TEXT, self.symbol_checker)
        self.text_args2.Bind(wx.EVT_TEXT, self.pre_view_add)
        self.text_args2.Bind(wx.EVT_TEXT, self.symbol_checker)

        """Для удаления"""
        self.combo_where_del.Bind(wx.EVT_COMBOBOX, self.combo_spin_del_switch)
        self.spin_where_del.Bind(wx.EVT_SPINCTRL, self.pre_view_del)
        self.spin_where_del.Bind(wx.EVT_TEXT, self.pre_view_del)
        self.spin_del.Bind(wx.EVT_SPINCTRL, self.pre_view_del)
        self.spin_del.Bind(wx.EVT_TEXT, self.pre_view_del)
        """Для замены"""
        self.txt_what_change.Bind(wx.EVT_TEXT, self.pre_view_change)
        self.txt_args_change.Bind(wx.EVT_TEXT, self.pre_view_change)
        self.txt_args_change.Bind(wx.EVT_TEXT, self.symbol_checker)
        """Регистр"""
        self.combo_registry.Bind(wx.EVT_COMBOBOX, self.get_registry_pos)
        """Кнопки"""
        self.btn_start.Bind(wx.EVT_BUTTON, self.on_start)
        self.btn_cancel.Bind(wx.EVT_BUTTON, self.on_cancel)

#   проверка: существование исходного имени
#   