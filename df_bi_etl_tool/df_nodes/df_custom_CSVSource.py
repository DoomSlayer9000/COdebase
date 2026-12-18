__author__ = 'dainier'
import brewery.ds.base as base
from brewery.nodes.base import SourceNode
import brewery.metadata
from brewery.ds.csv_streams import UnicodeReader
from brewery.ds.csv_streams import UTF8Recoder
from brewery.ds.csv_streams import storage_conversion
from brewery.ds.csv_streams import to_bool
import csv
import codecs
import cStringIO

class CustomCSVDataSource(base.DataSource):
    """docstring for ClassName

    Some code taken from OKFN Swiss library.
    """
    def __init__(self, resource, read_header=True, dialect=None, encoding=None,
                 detect_header=False, sample_size=200, skip_rows=None,
                 empty_as_null=True,fields=None, **reader_args):
        """Creates a CSV data source stream.

        :Attributes:
            * resource: file name, URL or a file handle with CVS data
            * read_header: flag determining whether first line contains header
              or not. ``True`` by default.
            * encoding: source character encoding, by default no conversion is
              performed.
            * detect_headers: try to determine whether data source has headers
              in first row or not
            * sample_size: maximum bytes to be read when detecting encoding
              and headers in file. By default it is set to 200 bytes to
              prevent loading huge CSV files at once.
            * skip_rows: number of rows to be skipped. Default: ``None``
            * empty_as_null: treat empty strings as ``Null`` values

        Note: avoid auto-detection when you are reading from remote URL
        stream.

        """
        self.read_header = read_header
        self.encoding = encoding
        self.detect_header = detect_header
        self.empty_as_null = empty_as_null

        self.sample_size = sample_size
        self.resource = resource
        self.reader_args = reader_args
        self.reader = None
        self.dialect = dialect

        self.close_file = False
        self.skip_rows = skip_rows
        self.fields = fields

    def initialize(self):
        """Initialize CSV source stream:

        #. perform autodetection if required:
            #. detect encoding from a sample data (if requested)
            #. detect whether CSV has headers from a sample data (if
            requested)
        #.  create CSV reader object
        #.  read CSV headers if requested and initialize stream fields

        If fields are explicitly set prior to initialization, and header
        reading is requested, then the header row is just skipped and fields
        that were set before are used. Do not set fields if you want to read
        the header.

        All fields are set to `storage_type` = ``string`` and
        `analytical_type` = ``unknown``.
        """

        self.file, self.close_file = open(self.resource,'r'),True

        handle = None

        if self.detect_header:

            sample = self.file.read(self.sample_size)

            # Encoding test
            sample = sample.encode('utf-8')
            sniffer = csv.Sniffer()
            self.read_header = sniffer.has_header(sample)

            self.file.seek(0)

        if self.dialect:
            if type(self.dialect) == str:
                dialect = csv.get_dialect(self.dialect)
            else:
                dialect = self.dialect

            self.reader_args["dialect"] = dialect

        # self.reader = csv.reader(handle, **self.reader_args)
        self.reader = UnicodeReader(self.file, encoding=self.encoding,
            empty_as_null=self.empty_as_null,
            **self.reader_args)

        if self.skip_rows:
            for i in range(0, self.skip_rows):
                self.reader.next()

        # Initialize field list
        if self.read_header:
            field_names = self.reader.next()

            # Fields set explicitly take priority over what is read from the
            # header. (Issue #17 might be somehow related)
            if not self.fields:
                fields = [ (name, "string", "default") for name in field_names]
                self.fields = brewery.metadata.FieldList(fields)

        if not self.fields:
            raise RuntimeError("Fields are not initialized. "
                               "Either read fields from CSV header or "
                               "set them manually")

        self.reader.set_fields(self.fields)

    def finalize(self):
        if self.file and self.close_file:
            self.file.close()

    def rows(self):
        if not self.reader:
            raise RuntimeError("Stream is not initialized")
        if not self.fields:
            raise RuntimeError("Fields are not initialized")
        return self.reader

    def records(self):
        fields = self.fields.names()
        for row in self.reader:
            yield dict(zip(fields, row))

class CustomCSVSourceNode(SourceNode):
    """Source node that reads comma separated file from a filesystem or a remote URL.

    It is recommended to configure node fields before running. If you do not do so, fields are
    read from the file header if specified by `read_header` flag. Field storage types are set to
    `string` and analytical type is set to `typeless`.

    """
    node_info = {
        "label" : "CSV Source",
        "icon": "csv_file_source_node",
        "description" : "Read data from a comma separated values (CSV) file.",
        "attributes" : [
            {
                "name": "resource",
                "description": "File name or URL containing comma separated values",
                },
            {
                "name": "fields",
                "description": "fields contained in the file",
                "type": "fields"
            },
            {
                "name": "read_header",
                "description": "flag determining whether first line contains header or not",
                "type": "flag",
                "default": "True"
            },
            {
                "name": "skip_rows",
                "description": "number of rows to be skipped",
                "type": "flag"
            },
            {
                "name": "encoding",
                "description": "resource data encoding, by default no conversion is performed"
            },
            {
                "name": "delimiter",
                "description": "record delimiter character, default is comma ','"
            },
            {
                "name": "quotechar",
                "description": "character used for quoting string values, default is double quote"
            }
        ]
    }
    def __init__(self, resource = None, *args, **kwargs):
        super(CustomCSVSourceNode, self).__init__()
        self.resource = resource
        self.args = args
        self.kwargs = kwargs
        self.stream = None
        self.fields = None
        self._output_fields = None

    @property
    def output_fields(self):
        if not self.stream:
            raise ValueError("Stream is not initialized")

        if not self._output_fields:
            raise ValueError("Fields are not initialized")

        return self._output_fields

    def initialize(self):
        self.stream = CustomCSVDataSource(self.resource, *self.args, **self.kwargs)

        if self.fields:
            self.stream.fields = self.fields

        self.stream.initialize()

        # FIXME: this is experimental form of usage
        self._output_fields = self.stream.fields.copy()
        self._output_fields.retype(self._retype_dictionary)

    def run(self):
        for row in self.stream.rows():
            self.put(row)

    def finalize(self):
        self.stream.finalize()
