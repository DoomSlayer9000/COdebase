from osv import fields, osv, orm
from tools.translate import _


class df_account_period_close(osv.osv):

    _name = 'account.period.close'
    _inherit = 'account.period.close'

    def check_close_module(self, cr, uid, subsystems={}, context=None):
        """
        Check if the the given modules are correct.

        @param modules:
        Tuples dictionary that contains the subsystem name as key and a tuple
        as value with two values:
        1- subsystem_state
        2- subsystem_problems_message
        e.g:
        {'subsystem_name':{period_id:['subsystem_state',
                            'subsystem_problems_message'],...}}

        @return:
        If at least one subsystem fails the period will not be balanced out and
        the return will be a tuples dictionary that contains the subsystem
        name as key and a tuple as value with two values:
        1- subsystem_state
        2- subsystem_problems_message
        e.g:
        {'subsystem_name':{period_id:['subsystem_state',
                                'subsystem_problems_message'],...}}

        """
        periods = context.get('active_ids')
        period_problems = {}
        invoices_ids = self.pool.get('account.invoice').search(cr, uid,
                                               [('state', 'in', ['open']),
                                                ('period_id', 'in', periods)])
        open_invoices = self.pool.get('account.invoice').browse(cr, uid,
                                                        invoices_ids, context)
        period_id = False
        for open_invoice in open_invoices:
            period_id = open_invoice.period_id.id
            if not period_id in periods:
                continue
            if open_invoice.move_id.state != 'posted':
                if not period_id in period_problems:
                    period_problems[period_id] = [True, ""]
                period_problems[period_id][0] = False
                period_problems[period_id][1] += _("Invoice '%s' journal entries not validated.") % open_invoice.number
        if period_problems:
            subsystems['invoice'] = period_problems
        return super(df_account_period_close, self).check_close_module(cr, uid,
                                                   subsystems, context=context)

df_account_period_close()
