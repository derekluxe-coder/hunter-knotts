import os
class _UD:
    DIRECTORY_PICTURES = 0
    DIRECTORY_DOCUMENTS = 1
class _GLib:
    UserDirectory = _UD
    @staticmethod
    def get_user_config_dir(): return os.path.expanduser("~/.gramps_cfg")
    @staticmethod
    def get_user_data_dir(): return os.path.expanduser("~/.gramps_data")
    @staticmethod
    def get_home_dir(): return os.path.expanduser("~")
    @staticmethod
    def get_user_cache_dir(): return os.path.expanduser("~/.gramps_cache")
    @staticmethod
    def get_user_special_dir(x): return os.path.expanduser("~/Pictures")
    @staticmethod
    def filename_to_uri(p, h=None): return "file:///" + str(p).replace("\\","/")
    @staticmethod
    def filename_from_uri(u): return u.replace("file:///","")
GLib = _GLib
