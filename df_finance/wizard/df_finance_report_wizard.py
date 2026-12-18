# -*- coding: utf-8 -*-
"""
Created on August, 2013
@author: ann
"""

from osv import osv, fields
from tools.translate import _
from ..df_finance_commons import DOCUMENT_GROUP


#def sub_dict(some_dict, keys, default=None):
#    """
#    Extract a Subset of a Dictionary
#    """
#    return dict([(k, some_dict.get(k, default)) for k in keys])


# The financial documents show his amount like 'credit' or 'debit'
#  in dependence of nature and state of the document
# Usually documents with:
#  - credit nature: show his amount like credit
#  - debit nature: show his amount like debit
#all_state = dict(transit=False, processed=False, returned=True, expired=True, cancelled=True, deposited=False)
#processed_state = sub_dict(all_state, ['processed', 'returned'])
#issued_state = sub_dict(all_state, ['transit', 'processed', 'returned'])
#expired_state = sub_dict(all_state, ['expired'])
#transit_state = sub_dict(all_state, ['transit', 'deposited'])
#cancelled_state = sub_dict(all_state, ['cancelled'])
#
#STATES_DOC_REPORT = {
#    'all': {'label': _('All'), 'states': all_state},
#    'processed': {'label': _('Processed'), 'states': processed_state},
#    'issued': {'label': _('Issued(IT-P)'), 'states': issued_state},
#    'expired': {'label': _('Expired'), 'states': expired_state},
#    'transit': {'label': _('In Transit'), 'states': transit_state},
#    'cancelled': {'label': _('Cancelled'), 'states': cancelled_state}
#}

STATES_DOC_REPORT = [('all',_('All')),
                     ('processed',_('Processed')),
                     ('issued',_('Issued(IT-P)')),
                     ('expired',_('Expired')),
                     ('transit',_('In Transit')),
                     ('cancelled',_('Cancelled'))
                     ]

REPORT_TEMPLATES = [('df_finance_multi_query', _('Register of Multi-Consultations for States of Document')),
                    ('df_finance_submayor', _('Sub-Major General of the Financial Availability')),
                    ('df_finance_last_balance', _('Last Balances Registered according to Books')),
                    ('df_finance_last_statement', _('Last Account Statement Registered')),
                    ('df_finance_carrying_indicator', _('Execution for Financial Indicators'))
                    ]


def get_document_categories(self, cr, uid, context=None):
    """
     Get all categories correlated to the types of documents belonging to bank and treasury
    """
    context = context or {}
    category_types = DOCUMENT_GROUP['bank'] + DOCUMENT_GROUP['treasury']
    obj_categ = self.pool.get('df.finance.document.category')
    categ_ids = obj_categ.search(cr, uid, [('type', 'in', category_types)])
    categ_ids_quit_duplicate = set(categ_ids)
    categ_ids = list(categ_ids_quit_duplicate)
    categs = obj_categ.read(cr, uid, categ_ids, ['name', 'id'], context)
    res = [(categ['id'], categ['name']) for categ in categs]
    return res


def account_child_by_currency(self, cr, uid, currency_id):
    """
    Get leaf bank accounts belonging to a currency and related at least
    with a financial document of the current user's company (uid)
    """
    eval_in_query = (uid, currency_id)
    cr.execute("""SELECT DISTINCT  df_finance_document.company_bank_account_id
                  FROM df_finance_document
                  INNER JOIN res_partner_bank
                        ON res_partner_bank.id = df_finance_document.company_bank_account_id
                  WHERE df_finance_document.company_id =
                        (SELECT res_users.company_id
                         FROM public.res_users WHERE res_users.id = %s)
                              AND res_partner_bank.currency = %s
                              AND df_finance_document.company_bank_account_id NOT IN
                                  (SELECT CASE WHEN res_partner_bank.parent_id IS NULL
                                               THEN 0 ELSE res_partner_bank.parent_id END
                                   FROM res_partner_bank) """, eval_in_query)
    res = cr.fetchall()
    return res


class df_finance_report_wizard(osv.osv_memory):
    """
    Wizard to show reports of finance
    """
    def on_change_currency(self, cr, uid, ids, currency_id, context=None):
        context = context or {}
        if currency_id:
            res = account_child_by_currency(self, cr, uid, currency_id)
            get_bank_account_ids = [str(item[0]) for item in res]
            str_bank_account_ids = str(get_bank_account_ids)        
        else:
            str_bank_account_ids = '[]'

        return {'value': {'bank_account_dummy_ids': str_bank_account_ids}}

    def _get_document_categories(self, cr, uid, context=None):
        return get_document_categories(self, cr, uid, context=context)

    def _get_partners(self, cr, uid, context=None):
        """
        Get partners related at least with a financial document of the current user's company.
        A partner only can be a supplier or a customer.
        """
        cr.execute("""SELECT DISTINCT DOC.partner_id, PARTNER.name
                      FROM df_finance_document DOC
                      INNER JOIN res_partner PARTNER ON (PARTNER.id = DOC.partner_id )
                      WHERE  DOC.company_id =
                                (SELECT res_users.company_id FROM res_users WHERE res_users.id = %s)
                              AND (PARTNER.supplier OR PARTNER.customer)""", (uid,))
        res = cr.fetchall()
        return res

    def _get_analytic_account_ids(self, cr, uid, context=None):
        """
        Get analytic accounts related at least with a financial document of the current user's company. 
        """
        cr.execute("""SELECT DISTINCT ANALYTIC.id
                      FROM df_finance_document_line LINE
                      INNER JOIN account_analytic_account ANALYTIC ON (ANALYTIC.id = LINE.analytic_id)
                      WHERE LINE.analytic_id IS NOT NULL 
                            AND ANALYTIC.type = 'normal'
                            AND ANALYTIC.company_id = 
                                (SELECT res_users.company_id FROM res_users WHERE res_users.id = %s)                
                    """, (uid,))
        
        res = cr.fetchall()
        analytic_account_ids = [ r[0] for r in res]
        return analytic_account_ids
    
    def _get_analytic_accounts(self, cr, uid, context=None):
        context = context or {}
        global analytic_ids 
        analytic_ids = self._get_analytic_account_ids(cr, uid, context=context)
        obj_analytic_account = self.pool.get('account.analytic.account')
        res = obj_analytic_account.name_get(cr, uid, analytic_ids)
        return res

    def _get_states(self, cr, uid, context=None):
        return [(state, STATES_DOC_REPORT[state]['label']) for state in STATES_DOC_REPORT.keys()]

    def default_get(self, cr, uid, fields, context=None):
        context = context or {}
        res = super(df_finance_report_wizard, self).default_get(cr, uid, fields, context=context)
        res['bank_account_dummy_ids'] = '[]'
        res['analytic_account_dummy_ids'] = str(analytic_ids) if analytic_ids else '[]'
        
        pool_module = self.pool.get('ir.module.module')
        module = 'df_bank'
        module_ids = pool_module.search(cr, uid, [('name', '=', module),
                                               ('state', 'in', ['installed'])])
        REPORT_TEMPLATES_MOD = [('','')]
        #Si no está instalado el módulo de banco
        if not module_ids:
            #Se elimina de la lista la plantilla del reporte del último estado
            #estado de cuenta
            for key, value in REPORT_TEMPLATES:
                if key not in ['df_finance_last_statement'] and value:
                    REPORT_TEMPLATES_MOD.append((key, _(value)))
            res['report_template'] = REPORT_TEMPLATES_MOD
        return res

    _name = "df.finance.report.wizard"
    _description = "df.finance.report.wizard"
    _columns = {
        'currency_id': fields.many2one('res.currency', 'Currency', required=True),
        'bank_account_dummy_ids': fields.text(string='Company Bank Account'),
        'company_bank_account_ids': fields.many2many('res.partner.bank', string='Company Bank Account'),
        'type_id': fields.selection(_get_document_categories, 'Document Category'),
        'partner_id': fields.selection(_get_partners, 'Partner of the company'),
        #'analytic_ids': fields.many2one('account.analytic.account', 'Analytic Account'),
        'analytic_id': fields.selection(_get_analytic_accounts, 'Analytic Account'),
        'indicator_id': fields.many2one('df.indicator', 'Financial indicator'),
        'state': fields.selection(STATES_DOC_REPORT, 'Document´s state'),
        'emission_date_min': fields.date('From'),
        'emission_date_max': fields.date('To'),
        'detail_credit_debit': fields.selection([('credit', _('Credit')), ('debit', _('Debit'))], 'Only Detail'),
        'no_cancelled': fields.boolean('No Canceled'),
        'report_template': fields.selection(REPORT_TEMPLATES, "Report's Template", required=True),
        'notes': fields.text('Notes'),
        'group_by': fields.selection([('bank', _('Bank Agency')), ('categ', _('Categories Bank Account'))], 'Group By'),
        'show_cancel': fields.boolean('Show Cancelled Documents'),
        'calculate_surcharge_transit': fields.boolean('Calculate Surcharge about Egress in Transit'),
        'percent_surcharge': fields.float('Percent of Surcharge'),
        'no_show_balance_zero': fields.boolean("Don't show accounts with balance in zero"),
        'detail_flow': fields.selection([('processed', _('Detailing Flow for Documents Processed by Bank')),
                                ('issued', _('Detailing Flow for Issued-Processed Documents'))], 'Detail Flow'),
        'detail_analytic_account': fields.boolean(_('Details by Account Analytic')),
        'analytic_account_ids': fields.many2many('account.analytic.account', string=_('Analytic Account')),
        'analytic_account_dummy_ids': fields.text(string=_('Analytic Account')),
        'data': fields.binary('File', readonly=True),  
        'file_name': fields.char('Filename', 16, readonly=True),
    }
    
    
    def _act_getfile_indicator_report(self, cr, uid, ids, form, context=None):
        #name_file = _('Indicator')  + '.xls'
        from ..report.df_finance_carrying_indicator import df_finance_carrying_indicator
        from cStringIO import StringIO
        report_indicator = df_finance_carrying_indicator(cr, uid, context = context)
        report_indicator_get = report_indicator.get_xls_indicator_report(form)
        fp = StringIO()
        report_indicator_get.save(fp)      
        fp.seek(0)
        data = fp.read()
        fp.close()
        return data.encode('base64')  

    def print_report(self, cr, uid, ids, context=None):
        if context is None: context = {}
        data_wizard = self.read(cr, uid, ids)[0]
        if data_wizard['report_template'] != 'df_finance_carrying_indicator':
            datas = {'form': data_wizard }            
            return {
                'type': 'ir.actions.report.xml',
                'report_name': datas['form']['report_template'],
                'datas': datas,
            }
        else:             
            report_xls = self._act_getfile_indicator_report(cr, uid, ids, data_wizard, context=context)

            new_wizard = self.pool.get('df.finance.wizard.report.export')
            
            partial_id = new_wizard.create(cr, uid, {'data': report_xls, 'file_name': _('Indicators') + '.xls'}, context=dict(context, active_ids=ids))            
            
            data_obj = self.pool.get('ir.model.data')
            data_id = data_obj._get_id(cr, uid, 'df_finance', 'df_finance_wizard_export_form')
            
            view_id = False
            if data_id:
                view_id = data_obj.browse(cr, uid, data_id, context=context).res_id        
                   
            return {
                'name':_("Export Report"),
                'view_mode': 'form',
                'view_id': False,
                'view_type': 'form',
                'res_model': 'df.finance.wizard.report.export',
                'res_id': partial_id,
                'type': 'ir.actions.act_window',
                'nodestroy': True,
                'target': 'new',
                'domain': '[]',
                'context': dict(context, active_ids=ids),
                'views': [(view_id, 'form')]
            }  

df_finance_report_wizard()

class df_finance_wizard_report_export(osv.osv_memory):
    _name = "df.finance.wizard.report.export"
    _columns = {
                 'data': fields.binary('File', readonly=True),
                 'file_name': fields.char('Filename', 16, readonly=True),
                
               }
    def act_destroy(self, *args):
        return {'type':'ir.actions.act_window_close' }    

df_finance_wizard_report_export()