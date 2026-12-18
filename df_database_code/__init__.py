import openerp
openerp.conf.server_wide_modules.append('df_database_code')

from . import controllers
