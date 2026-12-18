import time
from datetime import datetime
from dateutil.relativedelta import relativedelta
from operator import itemgetter
import netsvc
import pooler
from osv import fields, osv
import decimal_precision as dp
from tools.translate import _


class df_account_type(osv.osv):
    """
    Class purpose:
        - Solution accounting class account type of the Company 'Desoft',
          by extension class that inherits from the class of original bills 'OpenERP'.

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of the Account Type of OpenERP.

    Inherited model:
        - account.account.type

    Model Fields:
        - close_method: { type: (selection), help: (Set here the method that will be used to
                                                    generate the end of year journal entries for all
                                                    the accounts of this type.) }

    Restrictions:
        - none

    Related Views:
        - none

    """
    _name = "account.account.type"
    _inherit = "account.account.type"
    _description = "Account Type"

    _columns = {
        'close_method': fields.selection([('none', 'None'),
                                          ('cnominal', 'Cierre Nominal'),
                                          ('creal', 'Cierre Real')],
                                         'Deferral Method', required=True,
                        help="""Set here the method that will be used to \
                        generate the end of year journal entries for all \
                        the accounts of this type. The methods are:\n

 'None' means that nothing will be done.\n
 'Cierre Nominal': When this types of accounts are closed, means that its will
  came to have the ammount in cero .\n
 'Cierre Real': When this types of accounts are closed, means that the ammount
 is cero but in the new fiscal exercise the ammount its reintegrated."""),
                }

df_account_type()
