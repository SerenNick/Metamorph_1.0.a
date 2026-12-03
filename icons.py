import wx
from os.path import exists, join
from configs import iconsPath

class ICONS:
    def __init__(self):
        self.iconMap = {}
        self.loadIcons()
        self.setUp_img()

    def loadIcons(self):
        iconsImg = {'file': 'file16.png',
                    'folder': 'folder16.png',
                    'folder_on': 'folderOpen.png',
                    'reserve': 'nuke.png',
                    'logo': 'meta.png'
                    }

        for type, name in iconsImg.items():
            iconPath = join(iconsPath, name)
            if exists(iconPath):
                self.iconMap[type] = wx.Bitmap(iconPath, wx.BITMAP_TYPE_PNG)

    def setUp_img(self):
        self.imgList = wx.ImageList(16, 16)
        self.iconIndex = {}

        if 'file' in self.iconMap:
            idx = self.imgList.Add(self.iconMap['file'])
            self.iconIndex['file'] = idx
        if 'folder' in self.iconMap:
            idx = self.imgList.Add(self.iconMap['folder'])
            self.iconIndex['folder'] = idx
        if 'reserve' in self.iconMap:
            idx = self.imgList.Add(self.iconMap['reserve'])
            self.iconIndex['reserve'] = idx
        if 'logo' in self.iconMap:
            idx = self.imgList.Add(self.iconMap['logo'])
            self.iconIndex['logo'] = idx

