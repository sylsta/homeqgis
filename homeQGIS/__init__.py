"""Entry point called by QGIS when the plugin is loaded."""


def classFactory(iface):
    from .plugin_main import ValetudoPlugin
    return ValetudoPlugin(iface)
