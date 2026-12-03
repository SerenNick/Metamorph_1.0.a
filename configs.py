import wx
import sys
import configparser

from os import getenv, environ, makedirs
from os.path import join, exists, dirname, abspath

BLACK_LIST_SYMBOLS = ['|', '/', '*', '?', '<', '>', '"']
BLACK_LIST_NAME_SYMBOLS = ['|', '/', '*', '?', '<', '>', '"', ':', '\\']

RGB = {'g' : (200, 255, 200), # light green
       'dg': (125, 250, 125), # green
       'y' : (255, 255, 150), # yellow
       'o' : (255, 200,  50), # orange
       'r' : (255, 175, 175), # red
       'b' : (161, 219, 240)  # blue
       }

PERMISSION = ['Мне сюда нельзя. Сорян((',
              'Это папка 18+, сюда без сопровождения нельзя.',
              'Я еще не дорос до посещения этой директории',
              'Я бы мог рассказать, что тут, но мне самому не говорят',
              'Не прошли фейс-контроль',
              'Простите! Четвертое измерение безвременно не доступно, разворачиваемся',
              'Смелость города берет, но для посещения этой директории одной смелости не достаточно, нужны еще и права',
              'Если раньше вам сюда было можно, то сейчас не можно',
              'Баба Маша с метлой дальше не пускает'
              ]

blackHall = [' Тут пусто. Совсем',
             ' Стоит поискать под другим камнем. Тут пусто',
             ' Вы достигли края обозримой вселенной. Дальше только пустота',
             ' Узрите, Великое Ничто',
             ' Тут нечего ловить']

user = getenv("USERPROFILE")

appDataDir = join(environ.get('APPDATA'), 'Metamorph')
userDocDir = join(user, 'Documents', 'Metamorph')
configDirs = [appDataDir, userDocDir]
configName = 'configs.ini'

configs = configparser.ConfigParser()


class Configs:
    def __init__(self, prnt):
        self.prnt = prnt
        self.config_load()
        self.prnt.Bind(wx.EVT_CLOSE, self.config_save)

    def config_save(self, event):
        try:
            pos_x, pos_y = self.prnt.GetPosition()
            win_w, win_h = self.prnt.GetSize()
            winSplit = self.prnt.winSplitter.GetSashPosition()
            vSplit = self.prnt.tab1.splitter_v.GetSashPosition()

            configs['window'] = {'pos_x': pos_x,
                                 'pos_y': pos_y,
                                 'win_w': win_w,
                                 'win_h': win_h,
                                 'winSplitter': winSplit,
                                 'verticalSplitter': vSplit
                                  }

        except Exception as error:
            print('config:', error)
            return

        _dir_ = self.configDirChecker()


        try:
            configPath = join(_dir_, configName)
            with open(configPath, 'w', encoding='utf-8') as f:
                configs.write(f)

        except Exception as e:
            print('config writing error: ', e)
            pass

        event.Skip()

    def config_load(self):
        _dir_ = self.configDirChecker()
        try:
            configPath = join(_dir_, configName)
            configs.read(configPath, encoding='utf-8')
            if 'window' in configs:
                config = configs['window']
                pos_x = int(config.get('pos_x', 100))
                pos_y = int(config.get('pos_y', 100))
                win_w = int(config.get('win_w', 700))
                win_h = int(config.get('win_h', 800))
                win_split = int(config.get('winSplitter', 300))
                v_split = int(config.get('verticalSplitter', 210))

                self.prnt.SetPosition((pos_x, pos_y))
                self.prnt.SetSize((win_w, win_h))
                if hasattr(self.prnt, 'winSplitter'):
                    self.prnt.winSplitter.SetSashPosition(win_split)
                if hasattr(self.prnt, 'splitter_v'):
                    self.prnt.tab1.splitter_v.SetSashPosition(v_split)

        except Exception as e:
            print(1,e)

    def configDirChecker(self):
        for dir_ in configDirs:
            if not exists(dir_):
                try:
                    makedirs(dir_)
                    return dir_
                except Exception as e:
                    print(e)
                    pass
            else:
                return dir_

def appPATH():
    if hasattr(sys, "frozen"):
        return dirname(sys.executable)
    else:
        return dirname(abspath(__file__))

def iconsPATH():
    return join(appPATH(), 'icons')

appPath = appPATH()
iconsPath = iconsPATH()

# допилить эксепшены