from osv import osv
from osv import fields
from osv import orm


class df_finance_distribution(osv.osv):

    _name = 'df.indicator'
    _inherit = 'df.indicator'

    _columns = {
                'distribution': fields.boolean('distribution'),
    }
    _defaults = {
                 'distribution': False,
    }
df_finance_distribution()
