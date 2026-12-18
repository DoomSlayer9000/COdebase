# -*-coding:utf-8-*-

from osv import osv, fields
from tools.translate import _


class df_change_state_step(osv.osv_memory):
    """
    This wizard is used to state changes
    (expired, canceled, processed, returned).
    code: type char,
    partner_id: type many2one,
    emission_date: type date,
    state_date: type date,
    observations: type text,
    """
    _name = 'df.change.state.step'

    _columns = {
                'code': fields.char('Code', size=64),
                'partner_id': fields.many2one('res.partner', 'Partner'),
                'emission_date': fields.date('Emission'),
                'state_date': fields.date('State Date'),
                'observations': fields.text('Observations'),
                }

    def _get_data(self, cr, uid, doc_id, context=None):
        """
        This function _get_data: Function that obtain the data of
        the finance document.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param doc_id: document id,
        @param context: context arguments, like lang, time zone,
        @return: Returns a dictionary that contains the necesary data of the
        finance document.
        """
        if context is None:
            context = {}
        if 'active_model' in context:
            data_doc = self.pool.get(context['active_model']).read(cr, uid,
                                                                   doc_id,
                              ['code', 'partner_id', 'emission_date'], context)
            return data_doc
        return {'code': ' ', 'partner_id': False, 'emission_date': False}

    def _set_code(self, cr, uid, context=None):
        """
        This function _set_code: Function that use the document code for
        show in the code field.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param context: context arguments, like lang, time zone,
        @return: Returns a dictionary that contains the code that is
        show in the wizard.
        """

        """Fill in the code field from the document code. """
        if context is None:
            context = {}
        code = 0
        if 'active_id' in context:
            data_doc = self._get_data(cr, uid, context['active_id'], context)
            code = data_doc['code']
        return code

    def _set_partner(self, cr, uid, context=None):
        """
        This function _set_partner: Function that use the document partner for
        show in the partner field.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param context: context arguments, like lang, time zone,
        @return: Returns a dictionary that contains the partner that is
        show in the wizard.
        """
        if context is None:
            context = {}
        partner = 0
        if 'active_id' in context:
            data_doc = self._get_data(cr, uid, context['active_id'], context)
            if data_doc['partner_id']:
                partner = data_doc['partner_id'][0]
        return partner

    def _set_emission_date(self, cr, uid, context=None):
        """
        This function _set_emission_date: Function that use the document
        emission date for show in the emission_date field.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param context: context arguments, like lang, time zone,
        @return: Returns a dictionary that contains the emission date that is
        show in the wizard.
        """
        if context is None:
            context = {}
        emission_date = False
        if 'active_id' in context:
            data_doc = self._get_data(cr, uid, context['active_id'], context)
            emission_date = data_doc['emission_date']
        return emission_date

    _defaults = {
                 'state_date': fields.date.context_today,
                 'code': _set_code,
                 'partner_id': _set_partner,
                 'emission_date': _set_emission_date,
        }

    _constraints = []

    def open_change_state(self, cr, uid, ids, state_from, state_to, doc_id,
                          document_id, model, context=None):
        """
        This function open_change_state: Function that displays
        the wizard parameterized according to the state of the document.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param state_from: actual state of the finance document,
        @param state_to: next state of the finance document,
        @param doc_id: is the model id Ex: df.treasury.effect,
        @param document_id: is the id of the financial document,
        @param model: for models that inherit by 
        delegation(df.finance.document),
        @param context: context arguments, like lang, time zone,
        @return: Returns a dictionary that contains the value that enable
        the wizard parameterized according to the state of the document.
        """
        if context is None:
            context = {}
        self.pool.get(model).browse(cr, uid, document_id, context).child_ids
        data_obj = self.pool.get('ir.model.data')
        id2 = data_obj._get_id(cr, uid, 'df_finance',
                                'df_change_state_step_view')
        if id2:
            id2 = data_obj.browse(cr, uid, id2, context=context).res_id
        required_obsv = False
        invisible_obsv = False
        if state_to in ['cancelled', 'expired']:
            required_obsv = True
        value = {
                'view_type': 'form',
                'view_mode': 'form',
                'res_model': 'df.change.state.step',
                'views': [(id2, 'form'), (False, 'tree'), (False, 'calendar'),
                           (False, 'graph')],
                'type': 'ir.actions.act_window',
                'target': 'new',
                'context': {'state_from': state_from,
                            'state_to': state_to,
                            'document_id': document_id,
                            'required_obsv': required_obsv,
                            'invisible_obsv': invisible_obsv,
                            'model': model,
                            'doc_id': doc_id}
           }
        if state_to == 'cancelled':
            value['name'] = _('Canceling a document')
        elif state_to == 'expired':
            value['name'] = _('Overcoming a document')
        elif state_to == 'annulled':
            value['name'] = _('Aborting a document')
        elif state_to == 'processed':
            value['name'] = _('Processing a document')
        elif state_to == 'returned':
            value['name'] = _('Returning a document')
        return value

    def save_state_information(self, cr, uid, ids, context=None):
        """
        This function save_state_information: Function that save the data 
        of the wizard.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param context: context arguments, like lang, time zone,
        @return: Returns a dictionary that contains the action that enable
        the close window.
        """
        if context is None:
            context = {}
        model = context['model']
        doc_id = context['doc_id']
        document_id = context['document_id']
        state_to = context['state_to']
        state_from = context['state_from']
        pool_state_hist = self.pool.get('df.finance.state.historic')
        tracet_status_ids = pool_state_hist.search(cr, uid,
                        [('finance_document_id', '=', context['document_id'])])
        status_date = pool_state_hist.browse(cr, uid,
                      tracet_status_ids[len(tracet_status_ids) - 1]).state_date
        obj = self.browse(cr, uid, ids[0])
        if obj.state_date < status_date:
            raise osv.except_osv(_('Error'),
                                 _("The state date must be greater than or "
                                   "equal than the last state date."))
        historic_record = {}
        login_user = self.pool.get('res.users').browse(cr, uid, uid).name
        historic_record['user_name'] = login_user
        historic_record['state_date'] = obj.state_date
        historic_record['observations'] = obj.observations
        historic_record['finance_document_id'] = context['document_id']
        historic_record['state_key'] = context['state_to']
        res = {'state': state_to, 'status_bar': state_to}
        if state_to == 'expired':
            res['due_date'] = obj.state_date
        pool_doc = self.pool.get(model)
        document = self.pool.get('df.finance.document').browse(cr, uid,
                                                  document_id, context=context)
        pool_doc.write(cr, uid, doc_id, res, context=context)
        state_hist_id = pool_state_hist.create(cr, uid, historic_record)
        if state_to == 'expired' or state_to == 'cancelled':
            pool_module = self.pool.get('ir.module.module')
            module = 'df_cash'
            module_ids = pool_module.search(cr, uid, [('name', '=', module),
                                               ('state', 'in', ['installed'])])
            flag = False
            if document.type == 'check' and document.nature == 'credit':
                if module_ids:
                    flag = False
                else:
                    flag = True
            else:
                flag = True

            if flag and document._check_period(obj.state_date,
                                               context=context):
                pool_doc.df_create_account_move(cr, uid, ids, document,
                                                state_from, state_to,
                                                document_id, obj.state_date,
                                                state_hist_id, context=context)
        elif state_to == 'processed' or state_to == 'returned':
            pool_module = self.pool.get('ir.module.module')
            module = 'df_bank'
            module_ids = pool_module.search(cr, uid, [('name', '=', module),
                                               ('state', 'in', ['installed'])])
            if not module_ids and document._check_period(obj.state_date,
                                               context=context):
                pool_doc.df_create_account_move(cr, uid, ids, document,
                                                state_from, state_to,
                                                document_id, obj.state_date,
                                                state_hist_id, context=context)

        return {'type': 'ir.actions.act_window_close'}

    def action_cancel(self, cr, uid, ids, context=None):
        """
        This function action_cancel: Function that close the window.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param context: context arguments, like lang, time zone,
        @return: Returns a dictionary that contains the action that enable
        the close window.
        """
        return {'type': 'ir.actions.act_window_close'}

    def fields_view_get(self, cr, user, view_id=None, view_type='form',
                        context=None, toolbar=False, submenu=False):
        """
        This function fields_view_get: Function that modifier the string
        associate the partner field.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param user: the current user’s ID for security checks,
        @param view_id: view_id,
        @param view_type: view_type,
        @param context: context arguments, like lang, time zone,
        @param toolbar: toolbar,
        @param submenu: submenu,
        @return: Returns a dictionary that contains values of the
        view modified.
        """
        res = super(df_change_state_step, self).fields_view_get(cr, user,
                                                            view_id,
                                                            view_type, context,
                                                            toolbar=toolbar,
                                                            submenu=submenu)
        if view_type == 'form':
            partner_string = ''
            if 'nature' in context:
                if context['nature'] == 'debit':
                    partner_string = _('Supplier')
                elif context['nature'] == 'credit':
                    partner_string = _('Customer')
            res['fields']['partner_id']['string'] = partner_string

        return res

df_change_state_step()
