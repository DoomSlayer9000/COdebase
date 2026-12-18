#-*- coding:utf-8 -*-
import datetime
from dateutil.relativedelta import relativedelta
from osv import fields, osv
from tools.translate import _
from openerp.addons.df_finance.df_finance_document import \
                                                        register_document_type
from openerp.addons.df_finance.df_finance_document import CASH_DOCUMENTS

register_document_type('cash', 'advanced_traveler_payment',
                       desc='Advanced traveler payment')


class df_advanced_traveler_payment(osv.osv):

    """ This class is redefine for use the function status bar.
        Is inherit of the df.cash.document class
     """

    _name = 'df.cash.document'
    _description = 'Advanced Traveler Payment'
    _inherit = 'df.cash.document'

    tipo = ''

    def _status_bar(self, cr, user, context=None):
        """
         This function _status_bar: Add states according to document type.
         @param self: the self object of class Python,
         @param cr: the current row, from the database cursor,
         @param uid: the current user’s ID for security checks,
         @param context: context arguments, like lang, time zone
         @return: Returns a dictionary that contains the status bar of
         cash document(Advanced Traveler Payment)
        """
        if context is None:
            context = {}
        else:
            if context.get('type'):
                self.tipo = context.get('type')

        res = super(df_advanced_traveler_payment, self).\
                                    _status_bar(cr, user, context)

        if self.tipo == 'advanced_traveler_payment':
            res.insert(1, ('pend_liquidate', _('Pending to liquidate')))
            res.insert(2, ('liquidated', _('Liquidate')))
            res.insert(3, ('reimbursement', _('Reimbursement')))
            res.insert(4, ('returned', _('Returned')))
        return res

    def days_calculator(self, cr, uid, ids,
                    string_departure_date, string_return_date,
                                                    field, context=None):
        """
         This function days_calculator: Calculate days between two dates.
         @param self: the self object of class Python,
         @param cr: the current row, from the database cursor,
         @param uid: the current user’s ID for security checks,
         @param ids: list of id,
         @param string_departure_date: departure date,
         @param string_return_date: return date,
         @param field: field name,
         @param context: context arguments, like lang, time zone
         @return: Returns a dictionary that contains the days between two dates.
        """
        if context is None:
            context = {}
        days = ''
        if string_departure_date and string_return_date:
            departure_date = datetime.datetime.strptime(string_departure_date,
                                                   '%Y-%m-%d')
            return_date = datetime.datetime.strptime(string_return_date,
                                                   '%Y-%m-%d')
            days = return_date - departure_date
            days = days.days
            if days < 0:
                raise osv.except_osv(_('Error'),
                _('The return date can not be before to departure date'))
        return {
                'value': {field: days}
                }

    def date_order(self, cr, uid, ids, state, context=None):
        """
         This function date_order: Check out the order dates by
         document type and state.
         @param self: the self object of class Python,
         @param cr: the current row, from the database cursor,
         @param uid: the current user’s ID for security checks,
         @param ids: list of id,
         @param state: state,
         @param context: context arguments, like lang, time zone
         @return: Return true or false if order dates by
         document type and state.
        """
        if context is None:
            context = {}

        document_type = self.browse(cr, uid, ids[0], context=context).type

        if document_type == "advanced_traveler_payment" \
                or document_type == "advanced_petty_payment":
            adv = self.browse(cr, uid, ids, context=context)[0]

            authorization_date = datetime.datetime.strptime(\
                                    adv.authorization_date, '%Y-%m-%d')

            emission_date = datetime.datetime.strptime(\
                                    adv.emission_date, '%Y-%m-%d')

            if adv.estimated_date_departure:
                estimated_date_departure = datetime.datetime.strptime(\
                                    adv.estimated_date_departure, '%Y-%m-%d')

            if adv.estimated_date_return:
                estimated_date_return = datetime.datetime.strptime(\
                                    adv.estimated_date_return, '%Y-%m-%d')

            delivery_date = False
            date_of_receipt = False
            departure_date = False
            return_date = False
            settlement_date = False

            if adv.delivery_date:
                delivery_date = datetime.datetime.strptime(\
                                            adv.delivery_date, '%Y-%m-%d')
            if  adv.date_of_receipt:
                date_of_receipt = datetime.datetime.strptime(\
                                            adv.date_of_receipt, '%Y-%m-%d')
            if adv.departure_date and state != 'returned':
                departure_date = datetime.datetime.strptime(\
                                            adv.departure_date, '%Y-%m-%d')
            if adv.return_date and state != 'returned':
                return_date = datetime.datetime.strptime(\
                                            adv.return_date, '%Y-%m-%d')
            if adv.settlement_date:
                settlement_date = datetime.datetime.strptime(
                                            adv.settlement_date, '%Y-%m-%d')

            type_doc_id = self.pool.get('df.finance.document.type').search(cr,
                            uid, [('type', '=', 'advanced_traveler_payment')],
                                context=context)
            type_doc_obj = self.pool.get('df.finance.document.type').browse(cr,
                                                     uid, type_doc_id,
                                                     context=context)
            if type_doc_obj:
                for type_obj in type_doc_obj:
                    if type_obj.life > 0:
                        var = type_obj.life - 1
            if var >= 0:
                due_date = emission_date + relativedelta(days=+var)
            else:
                due_date = relativedelta(days=0)

            if document_type == 'advanced_traveler_payment':
                if date_of_receipt:
                    if delivery_date:
                        if authorization_date > emission_date\
                          or emission_date > delivery_date\
                          or delivery_date > date_of_receipt\
                          or date_of_receipt > estimated_date_departure\
                          or estimated_date_departure > estimated_date_return\
                          or estimated_date_return > due_date:
                            return False
                    else:
                        if authorization_date > emission_date\
                          or emission_date > date_of_receipt\
                          or date_of_receipt > estimated_date_departure\
                          or estimated_date_departure > estimated_date_return\
                          or estimated_date_return > due_date:
                            return False
                else:
                    if delivery_date:
                        if authorization_date > emission_date\
                          or emission_date > delivery_date\
                          or delivery_date > estimated_date_departure\
                          or estimated_date_departure > estimated_date_return\
                          or estimated_date_return > due_date:
                            return False
                    else:
                        if authorization_date > emission_date\
                          or emission_date > estimated_date_departure\
                          or estimated_date_departure > estimated_date_return\
                          or estimated_date_return > due_date:
                            return False

            #This loop calculates the value of "case" using the list
            #"position_list" as a pattern of binary position in function of the
            #number of items in the list "fields_lists"
            fields_list = [
                           delivery_date,
                           date_of_receipt,
                           departure_date,
                           return_date,
                           settlement_date
                           ]
            case = 0
            position_list = []
            for i in range(len(fields_list)):
                if i == 0:
                    position_list.append(1)
                else:
                    position_list.append(position_list[i - 1] * 2)

                if fields_list[i]:
                    case += position_list[i]

            if case == 1:
                if emission_date > delivery_date \
                    or delivery_date > due_date:
                    return False

            elif case == 3:
                if emission_date > delivery_date \
                    or delivery_date > date_of_receipt \
                    or date_of_receipt > due_date:
                    return False

            elif document_type == 'advanced_traveler_payment':
                if case == 7:
                    if emission_date > delivery_date \
                        or delivery_date > date_of_receipt \
                        or date_of_receipt > departure_date \
                        or departure_date > due_date:
                        return False

                elif case == 15:
                    if emission_date > delivery_date \
                        or delivery_date > date_of_receipt \
                        or date_of_receipt > departure_date \
                        or departure_date > return_date \
                        or return_date > due_date:
                        return False

                elif case == 31:
                    if authorization_date > emission_date \
                        or emission_date > delivery_date \
                        or delivery_date > date_of_receipt \
                        or date_of_receipt > departure_date \
                        or departure_date > return_date \
                        or return_date > settlement_date \
                        or settlement_date > due_date:
                        return False

                elif case == 19:
                    if state != 'returned'\
                        or authorization_date > emission_date \
                        or emission_date > delivery_date \
                        or delivery_date > date_of_receipt \
                        or date_of_receipt > settlement_date \
                        or settlement_date > due_date:

                        return False
                else:
                    return False
            elif document_type == 'advanced_petty_payment':
                if case == 19:
                    if authorization_date > emission_date \
                        or emission_date > delivery_date \
                        or delivery_date > date_of_receipt \
                        or date_of_receipt > settlement_date \
                        or settlement_date > due_date:
                        return False
                else:
                    return False

        return True

    def cartel(self, exceptions, context=None):
        """
         This function cartel: Grouping all messages in only one.
         @param self: the self object of class Python,
         @param exceptions: exceptions list,
         @param context: context arguments, like lang, time zone
         @return: Return all messages in only one.
        """
        if exceptions:
            exception_string = ''
            for exception in exceptions:
                exception_string += ('- ' + exception + '\n')
            raise osv.except_osv(_("Error"), exception_string)

    def advanced_pending_liquidate_precondition(self, cr,
                                                uid, ids, context=None):
        """
         This function advanced_pending_liquidate_precondition: Check the
         preconditions to change state pending to liquidate.
         @param self: the self object of class Python,
         @param cr: the current row, from the database cursor,
         @param uid: the current user’s ID for security checks,
         @param ids: list of id,
         @param context: context arguments, like lang, time zone
         @return: Return true or false if meet the preconditions to change
         state pending to liquidate.
        """
        if context is None:
            context = {}

        exceptions = []

        if not self.date_order(cr, uid, ids, 'pend_liquidate', context):
            exceptions.append(_('Dates are not chronologically correct.'))

        this_doc = self.browse(cr, uid, ids[0], context=context)

        chaining = this_doc.issued_for._table_name + ',' +\
                                         str(this_doc.issued_for.id)
        previous_petty_pending = self.search(cr, uid,
                        [('issued_for', '=', chaining),
                        ('state', '=', 'pend_liquidate'),
                        ('type', '=', 'advanced_petty_payment')],
                        context=context)
        if previous_petty_pending:
            exceptions.append(_('Selected creditor has an advanced '
                                        'petty payment pending to liquidate.'))

        previous_traveler_pending = self.search(cr, uid,
                        [('issued_for', '=', chaining),
                        ('state', '=', 'pend_liquidate'),
                        ('type', '=', 'advanced_traveler_payment')],
                        context=context)
        if previous_traveler_pending:
            exceptions.append(_('Selected creditor has an '
                        'advanced traveler payment pending to liquidate.'))

#        if not this_doc.period_id.id:
#            exceptions.append(_('You have to select a valid period.'))

        if not this_doc.date_of_receipt:
            exceptions.append(_('You have to select a valid date of receipt.'))

        if not this_doc.delivery_date:
            exceptions.append(_('You have to select a valid delivery date.'))

        if not this_doc.guarded_by:
            exceptions.append(_('You have to select a guarder.'))

        if not this_doc.line_ids:
            exceptions.append(_('Advanced should have concepts associated.'))

        for line in  this_doc.line_ids:
            if line.amount <= 0:
                exceptions.append(
                              _('Concepts most have an associated amount.'))
                break

        self.cartel(exceptions, context=context)
        return True

    def advanced_liquidate_precondition(self, cr, uid, ids, context=None):
        """
         This function advanced_liquidate_precondition: Check the preconditions
         to change state liquidated.
         @param self: the self object of class Python,
         @param cr: the current row, from the database cursor,
         @param uid: the current user’s ID for security checks,
         @param ids: list of id,
         @param context: context arguments, like lang, time zone
         @return: Return true or false if meet the preconditions to change
         state liquidated.
        """
        if context is None:
            context = {}

        exceptions = []

#        if not self.date_order(cr, uid, ids, 'liquidated', context):
#            exceptions.append(_('Dates are not chronologically correct.'))

        this_doc = self.browse(cr, uid, ids[0], context=context)

        if not this_doc.liquidated_by:
            exceptions.append(
                          _('You have to select who settled the advanced.'))

        if not this_doc.settlement_date:
            exceptions.append(_('You have to select the date which the '
                                                    'advanced was settled.'))

        if this_doc.type == 'advanced_traveler_payment':

            if not this_doc.departure_date:
                exceptions.append(_('You have to select the departure date.'))

            if not this_doc.return_date:
                exceptions.append(_('You have to select the return date.'))

            if this_doc.lodging_days > this_doc.real_days:
                exceptions.append(_('The days of lodging can not be more than '
                                                            'the real days.'))

        if not this_doc.line_ids:
            exceptions.append(_('Advanced should have concepts associated.'))

        check = False
        for line in  this_doc.line_ids:
            if line.amount_used > 0:
                check = True
                break
        if not check:
            exceptions.append(_('At less one concept must have an used amount '
                'associated otherwise you have to return the advanced.'))
#            raise osv.except_osv(_('Error'),
#                  _('At less one concept must have an used amount associated '
#                      'otherwise you have to return the advanced.'))
        self.cartel(exceptions, context=context)
        return True

    def advanced_returned_precondition(self, cr, uid, ids, context=None):
        """
         This function advanced_returned_precondition: Check the preconditions
         to change state returned.
         @param self: the self object of class Python,
         @param cr: the current row, from the database cursor,
         @param uid: the current user’s ID for security checks,
         @param ids: list of id,
         @param context: context arguments, like lang, time zone
         @return: Return true or false if meet the preconditions to change
         state returned.
        """
        if context is None:
            context = {}

        exceptions = []

        if not self.date_order(cr, uid, ids, 'returned', context):
            exceptions.append(_('Dates are not chronologically correct.'))
#            raise osv.except_osv(_('Error'),
#                _('Dates are not chronologically correct.'))

        self.write(cr, uid, ids, {
                                  "departure_date": None,
                                  "lodging_days": None,
                                  "return_date": None,
                                  }, context)

        this_doc = self.browse(cr, uid, ids[0], context=context)

        if not this_doc.liquidated_by:
            exceptions.append(_('You most select who return the advanced.'))
#            raise osv.except_osv(_('Error'),
#                _('You most select who return the advanced.'))
        if not this_doc.settlement_date:
            exceptions.append(_('You most select the settlement date.'))
#            raise osv.except_osv(_('Error'),
#                _('You most select the settlement date.'))
        if not this_doc.line_ids:
            exceptions.append(_('Advanced should have concepts associated.'))
#            raise osv.except_osv(_('Error'),
#                _('Advanced should have concepts associated.'))
        ids_list = []
        for l in this_doc.line_ids:
            ids_list.append(l.id)

        self.pool.get('df.finance.document.line').write(cr,
                        uid, ids_list, {"amount_used": 0}, context)

        self.cartel(exceptions, context=context)

        return True

    def write(self, cr, uid, ids, values, context=None):

        if context is None:
            context = {}

        for document in self.browse(cr, uid, ids, context=context):

            if document.type == 'advanced_traveler_payment':

                if 'estimated_date_departure' in values or \
                                            'estimated_date_return' in values:

                    if 'estimated_date_departure' in values:
                        string_departure_date = \
                                            values['estimated_date_departure']
                    else:
                        string_departure_date = \
                                            document.estimated_date_departure

                    if 'estimated_date_return' in values:
                        string_return_date = values['estimated_date_return']
                    else:
                        string_return_date = document.estimated_date_return

                    if string_departure_date and string_return_date:
                        departure_date = datetime.datetime.strptime(\
                                            string_departure_date, '%Y-%m-%d')
                        return_date = datetime.datetime.strptime(\
                                            string_return_date, '%Y-%m-%d')
                        days = return_date - departure_date
                        days = days.days
                        if days < 0:
                            raise osv.except_osv(_('Error'),
                              _('The return date can not be before to '
                                                            'departure date'))

                        days = {'estimated_days': days}

                        values.update(days)

                if 'departure_date' in values or 'return_date' in values:

                    if 'departure_date' in values:
                        string_departure_date = values['departure_date']
                    else:
                        string_departure_date = document.departure_date

                    if 'return_date' in values:
                        string_return_date = values['return_date']
                    else:
                        string_return_date = document.return_date

                    if string_departure_date and string_return_date:
                        departure_date = datetime.datetime.strptime(\
                                            string_departure_date, '%Y-%m-%d')
                        return_date = datetime.datetime.strptime(\
                                            string_return_date, '%Y-%m-%d')
                        days = return_date - departure_date
                        days = days.days
                        if days < 0:
                            raise osv.except_osv(_('Error'),
                              _('The return date can not be before to '
                                                            'departure date'))

                        days = {'real_days': days}

                        values.update(days)

        return super(df_advanced_traveler_payment, self).write(cr, uid,
                                                        ids, values, context)

    def create(self, cr, uid, values, context=None):

        if context is None:
            context = {}
        if context.get('type') == 'advanced_traveler_payment':
            string_departure_date = values['estimated_date_departure']
            string_return_date = values['estimated_date_return']
            days = ''
            if string_departure_date and string_return_date:
                departure_date = datetime.datetime.strptime(
                                                        string_departure_date,
                                                       '%Y-%m-%d')
                return_date = datetime.datetime.strptime(string_return_date,
                                                       '%Y-%m-%d')
                days = return_date - departure_date
                days = days.days
                if days < 0:
                    raise osv.except_osv(_('Error'),
                     _('The return date can not be before to departure date'))

            days = {'estimated_days': days}

            values.update(days)

        return super(df_advanced_traveler_payment, self).create(cr,
                                                    uid, values, context)

    def doc_pend_liquidate(self, cr, uid, ids, context=None):
        """
         This function doc_pend_liquidate: Change state pending to liquidate.
         @param self: the self object of class Python,
         @param cr: the current row, from the database cursor,
         @param uid: the current user’s ID for security checks,
         @param ids: list of id,
         @param context: context arguments, like lang, time zone
         @return: Return True.
        """
        if self.advanced_pending_liquidate_precondition(cr, uid, ids,
                                                        context=context):
            obj = self.browse(cr, uid, ids[0], context=context)
            state_from = obj.state
            talonary_data = self.pool.get('df.finance.document').\
                    _setting_talonary_sequence(cr, uid, [obj.document_id.id],
                                                context=context)
            self.write(cr, uid, ids, {'code': talonary_data['next_val'],
                    'state': 'pend_liquidate', 'status_bar': 'pend_liquidate',
                                'talonary_id': talonary_data['talonary_id']},
                                                            context=context)
            date = obj.emission_date
            state_hist_id = self.pool.get('df.finance.document'). \
                            _create_status_history(cr, uid,
                                                   [obj.document_id.id],
                                                    'pend_liquidate', date,
                                                         '', context=context)
            for doc in self.browse(cr, uid, ids, context=context):
                if doc.type in CASH_DOCUMENTS:
                    if doc.type in ['advanced_traveler_payment',
                                                'advanced_petty_payment']:
                        if self.pool.get('df.finance.document'). \
                            _check_period(cr, uid, [], date, context=context):
                            self.df_create_account_move(cr, uid, ids, obj,
                                                state_from, 'pend_liquidate',
                                                    obj.document_id.id, date,
                                                            state_hist_id,
                                                            context=context)
                        else:
                            raise osv.except_osv(_("Error"),
                                                _("This period is close"))
            return True

    def doc_liquidate(self, cr, uid, ids, context=None):
        """
         This function doc_pend_liquidate: Change state to liquidated.
         @param self: the self object of class Python,
         @param cr: the current row, from the database cursor,
         @param uid: the current user’s ID for security checks,
         @param ids: list of id,
         @param context: context arguments, like lang, time zone
         @return: Return True.
        """
        if self.advanced_liquidate_precondition(cr, uid, ids, context=context):
            obj = self.browse(cr, uid, ids[0], context=context)
            if self._check_property_accounts(cr, uid, ids, obj,
                                                        context=context):
                state_from = obj.state
                self.write(cr, uid, ids, {'state': 'liquidated',
                                          'status_bar': 'liquidated'},
                                                            context=context)
                date = obj.settlement_date
                state_hist_id = self.pool.get('df.finance.document'). \
                                _create_status_history(cr, uid,
                                                       [obj.document_id.id],
                                                        'liquidated', date,
                                                        '', context=context)
                for doc in self.browse(cr, uid, ids, context=context):
                    if doc.type in CASH_DOCUMENTS:
                        if doc.type in ['advanced_traveler_payment',
                                                    'advanced_petty_payment']:
                            if self.pool.get('df.finance.document'). \
                             _check_period(cr, uid, [], date, context=context):
                                self.df_create_account_move(cr, uid, ids, obj,
                                                    state_from, 'liquidated',
                                                    obj.document_id.id, date,
                                                              state_hist_id,
                                                              context=context)
                                sum_ = 0.0
                                for lines in doc.line_ids:
                                    sum_ += lines.amount_used
                                if doc.amount != sum_:
                                    context['surplus'] = True
                                    self.df_create_account_move(cr, uid, ids,
                                                doc, state_from, 'liquidated',
                                                      doc.document_id.id, date,
                                                                 state_hist_id,
                                                               context=context)
                            else:
                                raise osv.except_osv(_("Error"),
                                                    _("This period is close"))
            return True

    def doc_return(self, cr, uid, ids, context=None):
        """
         This function doc_return: Change state to returned.
         @param self: the self object of class Python,
         @param cr: the current row, from the database cursor,
         @param uid: the current user’s ID for security checks,
         @param ids: list of id,
         @param context: context arguments, like lang, time zone
         @return: Return True.
        """
        if self.advanced_returned_precondition(cr, uid, ids, context=context):
            obj = self.browse(cr, uid, ids[0], context=context)
            state_from = obj.state
            self.write(cr, uid, ids, {'state': 'returned',
                                      'status_bar': 'returned'},
                                                    context=context)
            date = obj.settlement_date
            state_hist_id = self.pool.get('df.finance.document'). \
                            _create_status_history(cr, uid,
                                                   [obj.document_id.id],
                                                       'returned', date,
                                                        '', context=context)
            for doc in self.browse(cr, uid, ids, context=context):
                if doc.type in CASH_DOCUMENTS:
                    if doc.type in ['advanced_traveler_payment',
                                                'advanced_petty_payment']:
                        if self.pool.get('df.finance.document'). \
                            _check_period(cr, uid, [], date, context=context):
                            self.df_create_account_move(cr, uid, ids, obj,
                                                state_from, 'returned',
                                                    obj.document_id.id, date,
                                                            state_hist_id,
                                                            context=context)
                        else:
                            raise osv.except_osv(_("Error"),
                                                _("This period is close"))
            return True


df_advanced_traveler_payment()
