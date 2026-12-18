import brewery.ds.base as base
from brewery.nodes.base import SourceNode
import brewery.metadata
from brewery.ds.sql_streams import SQLContext

try:
    import sqlalchemy

    # (sql type, storage type, analytical type)
    _sql_to_brewery_types = (
        (sqlalchemy.types.UnicodeText, "text", "typeless"),
        (sqlalchemy.types.Text, "text", "typeless"),
        (sqlalchemy.types.Unicode, "string", "set"),
        (sqlalchemy.types.String, "string", "set"),
        (sqlalchemy.types.Integer, "integer", "discrete"),
        (sqlalchemy.types.Numeric, "float", "range"),
        (sqlalchemy.types.DateTime, "date", "typeless"),
        (sqlalchemy.types.Date, "date", "typeless"),
        (sqlalchemy.types.Time, "unknown", "typeless"),
        (sqlalchemy.types.Interval, "unknown", "typeless"),
        (sqlalchemy.types.Boolean, "boolean", "flag"),
        (sqlalchemy.types.Binary, "unknown", "typeless")
    )
    _pg_types = {
    16: _sql_to_brewery_types[10],
    17: _sql_to_brewery_types[11],
    19: _sql_to_brewery_types[3], # name type
    20: _sql_to_brewery_types[4],
    21: _sql_to_brewery_types[4],
    23: _sql_to_brewery_types[4],
    25: _sql_to_brewery_types[1], # TEXT type
    26: _sql_to_brewery_types[4], # oid type
    700: _sql_to_brewery_types[5],
    701: _sql_to_brewery_types[5],
    829: _sql_to_brewery_types[3], # MACADDR type
    1000: _sql_to_brewery_types[11], # BOOL[]
    1003: _sql_to_brewery_types[11], # NAME[]
    1005: _sql_to_brewery_types[11], # INT2[]
    1007:_sql_to_brewery_types[11], # INT4[]
    1009: _sql_to_brewery_types[11], # TEXT[]
    1014: _sql_to_brewery_types[11], # CHAR[]
    1015: _sql_to_brewery_types[11], # VARCHAR[]
    1016: _sql_to_brewery_types[11], # INT8[]
    1021: _sql_to_brewery_types[11], # FLOAT4[]
    1022: _sql_to_brewery_types[11], # FLOAT8[]
    1042: _sql_to_brewery_types[3], # CHAR type
    1043:_sql_to_brewery_types[3], # VARCHAR type
    1082: _sql_to_brewery_types[7],
    1083: _sql_to_brewery_types[8],
    1114: _sql_to_brewery_types[8],
    1184: _sql_to_brewery_types[8], # timestamp w/ tz
    1186: _sql_to_brewery_types[9],
    1231: _sql_to_brewery_types[11], # NUMERIC[]
    1263: _sql_to_brewery_types[11], # cstring[]
    1700: _sql_to_brewery_types[5],
    2275: _sql_to_brewery_types[3], # cstring
}

    concrete_sql_type_map = {
        "string": sqlalchemy.types.Unicode,
        "text": sqlalchemy.types.UnicodeText,
        "date": sqlalchemy.types.Date,
        "time": sqlalchemy.types.DateTime,
        "integer": sqlalchemy.types.Integer,
        "float": sqlalchemy.types.Numeric,
        "boolean": sqlalchemy.types.SmallInteger
    }
except:
    from brewery.utils import MissingPackage
    sqlalchemy = MissingPackage("sqlalchemy", "SQL streams", "http://www.sqlalchemy.org/",
                                comment = "Recommended version is > 0.7")
    _sql_to_brewery_types = ()
    concrete_sql_type_map = {}

def split_table_schema(table_name):
    """Get schema and table name from table reference.

    Returns: Tuple in form (schema, table)
    """

    split = table_name.split('.')
    if len(split) > 1:
        return (split[0], split[1])
    else:
        return (None, split[0])


def fields_from_table(table):
    """Get fields from a table. Field types are normalized to the Brewery
    data types. Analytical type is set according to a default conversion
    dictionary."""

    fields = []

    for column in table.columns:
        field = brewery.metadata.Field(name=column.name)
        field.concrete_storage_type = column.type

        for conv in _sql_to_brewery_types:
            if issubclass(column.type.__class__, conv[0]):
                field.storage_type = conv[1]
                field.analytical_type = conv[2]
                break

        if not field.storage_type:
            field.storaget_tpye = "unknown"

        if not field.analytical_type:
            field.analytical_type = "unknown"

        fields.append(field)

    return brewery.metadata.FieldList(fields)
def fields_from_statement(result,engine):
    """Get fields from a table. Field types are normalized to the Brewery
    data types. Analytical type is set according to a default conversion
    dictionary."""

    fields = []

    for column in result.cursor.description:
        field = brewery.metadata.Field(name=column.name)
        field.concrete_storage_type = _pg_types[column.type_code][0]

        if column.type_code in _pg_types:
            field.storage_type = _pg_types[column.type_code][1]
            field.analytical_type = _pg_types[column.type_code][2]

        if not field.storage_type:
            field.storaget_tpye = "unknown"

        if not field.analytical_type:
            field.analytical_type = "unknown"

        fields.append(field)

    return brewery.metadata.FieldList(fields)

def concrete_storage_type(field, type_map={}):
    """Derives a concrete storage type for the field based on field conversion
       dictionary"""

    concrete_type = field.concrete_storage_type

    if not isinstance(concrete_type, sqlalchemy.types.TypeEngine):
        if type_map:
            concrete_type = type_map.get(field.storage_type)

        if not concrete_type:
            concrete_type = concrete_sql_type_map.get(field.storage_type)

        if not concrete_type:
            raise ValueError("unable to find concrete storage type for field '%s' "
                             "of type '%s'" % (field.name, field.storage_type))

    return concrete_type

class CustomSQLDataSource(base.DataSource):
    """docstring for ClassName
    """
    def __init__(self, connection=None, url=None,
                    table=None, statement=None, schema=None, autoinit = True,
                    **options):
        """Creates a relational database data source stream.

        :Attributes:
            * url: SQLAlchemy URL - either this or connection should be specified
            * connection: SQLAlchemy database connection - either this or url should be specified
            * table: table name
            * statement: SQL statement to be used as a data source (not supported yet)
            * autoinit: initialize on creation, no explicit initialize() is
              needed
            * options: SQL alchemy connect() options
        """

        super(CustomSQLDataSource, self).__init__()

        if not table and not statement:
            raise AttributeError("Either table or statement should be " \
                                 "provided for SQL data source")

        #if statement:
        #    raise NotImplementedError("SQL source stream based on statement " \
        #                              "is not yet implemented")

        if not options:
            options = {}

        self.url = url
        self.connection = connection

        self.table_name = table
        self.statement = statement
        self.schema = schema
        self.options = options

        self.context = None
        self.table = None
        self.fields = None

        if autoinit:
            self.initialize()

    def initialize(self):
        """Initialize source stream. If the fields are not initialized, then
        they are read from the table.
        """
        if not self.context:
            self.context = SQLContext(self.url, self.connection, self.schema)
        
        if not self.statement:
            if self.table is None:
                self.table = self.context.table(self.table_name)
            if not self.fields:
                self.read_fields()
            self.field_names = self.fields.names()
        else:
            self.statement_result = self.context.connection.execute(self.statement)
            self.read_fields()
            self.field_names = self.fields.names()

    def finalize(self):
        self.context.close()

    def read_fields(self):
        if not self.statement:
            self.fields = fields_from_table(self.table)
        else:
            self.fields = fields_from_statement(self.statement_result,self.context.connection.engine)
        return self.fields

    def rows(self):
        if not self.context:
            raise RuntimeError("Stream is not initialized")
        if not self.statement:
            return self.table.select().execute()
        else:
            return self.statement_result

    def records(self):
        if not self.context:
            raise RuntimeError("Stream is not initialized")
        fields = self.field_names
        for row in self.rows():
            record = dict(zip(fields, row))
            yield record
class CustomSQLSourceNode(SourceNode):
    """Source node that reads from a sql table.
    """
    node_info = {
        "label" : "Custom SQL Source",
        "icon": "sql_source_node",
        "description" : "Read data from a sql table.",
        "attributes" : [
            {
                 "name": "uri",
                 "description": "SQLAlchemy URL"
            },
            {
                 "name": "table",
                 "description": "table name",
            },
        ]
    }
    def __init__(self, *args, **kwargs):
        super(CustomSQLSourceNode, self).__init__()
        self.args = args
        self.kwargs = kwargs
        self.stream = None
        self._fields = None

    @property
    def output_fields(self):
        if not self.stream:
            raise ValueError("Stream is not initialized")

        if not self.stream.fields:
            raise ValueError("Fields are not initialized")

        return self.stream.fields

    def __set_fields(self, fields):
        self._fields = fields
        if self.stream:
            self.stream.fields = fields

    def __get_fields(self):
        return self._fields

    fields = property(__get_fields, __set_fields)

    def initialize(self):
        self.stream = CustomSQLDataSource(*self.args, **self.kwargs)
        self.stream.initialize()
        self._fields = self.stream.fields

    def run(self):
        for row in self.stream.rows():
            self.put(row)

    def finalize(self):
        self.stream.finalize()