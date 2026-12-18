__author__ = 'dainier'
# coding=utf-8
import csv
import codecs
import cStringIO
import base
import brewery.metadata
from brewery.nodes import TargetNode
import openerp
import base64
from sqlalchemy import create_engine
import openerp.osv.osv as osv
import logging

class CustomCSVTargetNode(TargetNode):
    """Node that writes rows into a comma separated values (CSV) file.

    :Attributes:
        * resource: target object - might be a filename or file-like object
        * write_headers: write field names as headers into output file
        * truncate: remove data from file before writing, default: True

    """
    node_info = {
        "label" : "CSV Target",
        "description" : "Write rows as comma separated values into a file",
        "attributes" : [
            {
                "name": "resource",
                "description": "Target object - file name or IO object."
            },
            {
                "name": "write_headers",
                "description": "Flag determining whether to write field names as file headers."
            },
            {
                "name": "truncate",
                "description": "If set to ``True`` all data from file are removed. Default ``True``"
            }
        ]
    }

    def __init__(self, write_headers=None, truncate=None, id = None,file_name = None,db_name = None):
        super(CustomCSVTargetNode, self).__init__()
        self.write_headers = write_headers
        self.truncate = truncate
        self.id = id
        self.file_name = file_name
        self.stream = None
        self.values = ""
        self.init = False
        self.queue = cStringIO.StringIO()
        self.writer = csv.writer(self.queue, dialect=csv.excel)
        self.encoder = codecs.getincrementalencoder("utf-8")()
        self.db_name = db_name

    def initialize(self):
        self.create_system_engine()
        self.init = True
        if self.write_headers:
            self.writerow(self.input_fields)

    def create_system_engine(self):
        config = openerp.tools.config
        db_host = config['db_host'] or 'localhost'
        db_port = config['db_port'] or '5432'
        engine = create_engine("postgres://%s:%s@%s:%s/%s" % (config['db_user'],config['db_password'],str(db_host),str(db_port),str(self.db_name)))
        self.conn = engine.connect()

    def writerow(self, row):
        new_row = []
        for value in row:
            if type(value) == unicode or type(value) == str:
                new_row.append(value.encode("utf-8"))
            elif value is not None:
                new_row.append(unicode(value))
            else:
                new_row.append(None)

        self.writer.writerow(new_row)
        # Fetch UTF-8 output from the queue ...
        data = self.queue.getvalue()
        data = data.decode("utf-8")
        # ... and reencode it into the target encoding
        data = self.encoder.encode(data)
        # write to the target stream
        self.values += data
        # empty queue
        self.queue.truncate(0)

    def append(self, obj):
        if type(obj) == dict:
            row = []
            for field in self.field_names:
                row.append(obj.get(field))
        else:
            row = obj

        self.writerow(row)

    def insertUpdateVals(self):
        self.conn.execute("UPDATE df_bi_etl_tool_csv_target SET file=%s::bytea,file_name=%s WHERE id=%s",(base64.encodestring(self.values),self.file_name,self.id))
        self.conn.close()

    def run(self):
        if not self.init:
            raise RuntimeError("Stream is not initialized")
        for row in self.input.rows():
            self.append(row)
        self.insertUpdateVals()

    def finalize(self):
        logging.info("Done.")
