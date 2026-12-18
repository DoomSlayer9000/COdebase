__author__ = 'dainier'
from brewery.nodes.base import Node
import brewery.metadata
from brewery.metadata import FieldMap, FieldList, Field
from brewery.common import FieldError
from ...df_bi.df_olap_engine.cache_engine import Cache
import logging

class ClearCacheNode(Node):

    """@organization Desoft SA Division Las Tunas

    ...That node allowd clear the system cache.

    """

    node_info = {
        "type": "output",
        "label" : "Clear Cache",
        "icon": "histogram_node",
        "description" : "Clear.........."
    }

    def __init__(self):

        super(ClearCacheNode,self).__init__()

    def run(self):

        cache = Cache()

        if not cache.flush():

            raise Exception("There is no set system cache.")


