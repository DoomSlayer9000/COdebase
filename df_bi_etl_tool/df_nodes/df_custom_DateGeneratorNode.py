__author__ = 'dainier'
from brewery.nodes.base import SourceNode
import brewery.ds.base as base
import brewery.metadata
from dateutil.relativedelta import *
from datetime import date
from datetime import timedelta

class DateGenerator(base.DataSource):
    """docstring for ClassName
    """
    def __init__(self, start_date=None, end_date=None,**options):
        """Creates a relational database data source stream.

        :Attributes:
            * url: SQLAlchemy URL - either this or connection should be specified
            * connection: SQLAlchemy database connection - either this or url should be specified
        """

        super(DateGenerator, self).__init__()

        if not start_date and not end_date:
            raise AttributeError("A date range should be provided.")

        if not options:
            options = {}

        self.start_date = start_date
        self.end_date = end_date

        self._months = ["Enero","Febrero","Marzo","Abril","Mayo","Junio","Julio","Agosto","Septiembre","Octubre","Noviembre","Diciembre"]

        self._short_months = ["ene","feb","mar","abr","may","jun","jul","ago","sep","oct","nov","dic"]

        self._week_day = ["Lunes","Martes","Miercoles","Jueves","Viernes","Sabado","Domingo"]

        self._week_day_short = ["Lun","Mar","Mie","Jue","Vie","Sab","Dom"]

        self._storage_fields = ['id_fecha','fecha','anno','mes','dia','mes_nombre','mes_nombre_corto','dia_semana','dia_semana_nombre','dia_semana_nombre_corto','trimestre','trimestre_nombre','trimestre_nombre_corto','semestre','semestre_nombre','semestre_nombre_corto','semana']

        self._storage_types = ['string','date','string','string','string','string','string','string','string','string','string','string','string','string','string','string','string']


        self.fields = None

    def initialize(self):
        """Initialize source stream. If the fields are not initialized, then
        they are read from the table.
        """

        iterator = (self.end_date - self.start_date).days

        result = {}

        self.fetch_all = []

        for i in range(iterator):

            current_date = self.start_date + timedelta(days = i)


            self.fetch_all.append((
                str(current_date.year) + str(current_date.month) + str(current_date.day),
                current_date,
                str(current_date.year),
                str(current_date.month),
                str(current_date.day),
                self._months[current_date.month - 1],
                self._short_months[current_date.month - 1],
                str(current_date.weekday()),
                self._week_day[current_date.weekday()],
                self._week_day_short[current_date.weekday()],
                self.get_trimestre(current_date)['trimestre'],
                self.get_trimestre(current_date)['trimestre_nombre'],
                self.get_trimestre(current_date)['trimestre_nombre_corto'],
                self.get_semestre(current_date)['semestre'],
                self.get_semestre(current_date)['semestre_nombre'],
                self.get_semestre(current_date)['semestre_nombre_corto'],
                self.NumberOfWeek(current_date),
                ))

        if not self.fields:
            self.fields = brewery.metadata.FieldList(zip(self._storage_fields,self._storage_types))
        self.field_names = self.fields.names()

    def finalize(self):
        self.fetch_all = []

    def NumberOfWeek(self,date1):

        first = date(year=date1.year,month=1,day=1)

        days = (date1 - first).days + 1

        if days%7 == 0:
            return days/7
        else:
            return days/7 +1

    def get_semestre(self,fecha):

        semestre = {}

        if fecha.month <= 6:

            semestre['semestre'] = "1"
            semestre['semestre_nombre'] = "Semestre 1"
            semestre['semestre_nombre_corto'] = "Sem 1"

        else:

            semestre['semestre'] = "2"
            semestre['semestre_nombre'] = "Semestre 2"
            semestre['semestre_nombre_corto'] = "Sem 2"

        return semestre

    def get_trimestre(self,fecha):

        trim = {}
        if fecha.month == 1 or fecha.month == 2 or fecha.month == 3:

            trim['trimestre'] = "1"

            trim['trimestre_nombre'] = "Trimestre 1"

            trim['trimestre_nombre_corto'] = "Trim 1"

        elif fecha.month == 4 or fecha.month == 5 or fecha.month == 6:

            trim['trimestre'] = "2"

            trim['trimestre_nombre'] = "Trimestre 2"

            trim['trimestre_nombre_corto'] = "Trim 2"

        elif fecha.month == 7 or fecha.month == 8 or fecha.month == 9:

            trim['trimestre'] = "3"

            trim['trimestre_nombre'] = "Trimestre 3"

            trim['trimestre_nombre_corto'] = "Trim 3"

        else:

            trim['trimestre'] = "3"

            trim['trimestre_nombre'] = "Trimestre 3"

            trim['trimestre_nombre_corto'] = "Trim 3"

        return trim

    def rows(self):
        if not self.fetch_all:
            raise RuntimeError("Stream is not initialized")
        return self.fetch_all

    def records(self):
        if not self.fetch_all:
            raise RuntimeError("Stream is not initialized")
        fields = self.field_names
        for row in self.rows():
            record = dict(zip(fields, row))
            yield record

class DateGeneratorNode(SourceNode):
    """Source node that reads from a sql table.
    """
    node_info = {
        "label" : "Date Generator",
        "icon": "sql_source_node",
        "description" : "Read data from a sql table.",
        "attributes" : [
            {
                "name": "start_date",
                "description": "Initial interval"
            },
            {
                "name": "end_date",
                "description": "End of interval",
                },
            ]
    }
    def __init__(self, start_date, end_date):
        super(DateGeneratorNode, self).__init__()
        self.start_date = start_date
        self.end_date = end_date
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
        self.stream = DateGenerator(self.start_date,self.end_date)
        self.stream.initialize()
        self._fields = self.stream.fields

    def run(self):
        for row in self.stream.rows():
            self.put(row)

    def finalize(self):
        self.stream.finalize()
