# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Business Applications
#    Copyright (c) 2011 OpenERP S.A. <http://openerp.com>
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU Affero General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################
from osv import fields, osv, orm
import logging
import time
from datetime import datetime
from openerp.addons.df_finance.df_finance_commons import DOCUMENT_GROUP
from tools.translate import _
from lxml import etree

_logger = logging.getLogger(__name__)


class df_finance_talonary(osv.osv):
    """
    This class allows you to define the sequences that will
    be used in financial documents.
    invisible_account: type boolean,
    required_account: type boolean,
    active: type boolean,
    prefix: type char, help="Prefix value of the record for the sequence",
    suffix: type char, help="Suffix value of the record for the sequence",
    number_start: type integer, help="Start number of this checkbook",
    current_number: type integer, help="Next number of this sequence",
    number_increment: type integer, help="The next number of the sequence
    will be incremented by this number",
    padding: type integer, help="OpenERP will automatically adds some '0'
    on the left of the 'Next Number' to get the required padding size.",
    company_talonary_id: type many2one,
    number_end: type integer, help="End number of this checkbook",
    account_id: type many2one, help="Bank account to which you 
    will attach the checkbook",
    document_type_id: type many2one, help="Financial document type
    for establishing the checkbook",
    acquired_date: type date, help="Date on which the checkbook is acquired",
    responsible: type reference,
    cant_talonary: type function,
    remaining_stubs: type function,
    type_doc: type boolean,
    _check_talonary_rank: The End number has to be bigger than Start Number,
    _check_start_number: The Start number has to be bigger than zero,
    _check_end_number_valid: The End number has to be bigger or equal than zero,
    _check_increment_number: The Increment Number has to be bigger than zero,
    _check_padding: The Padding has to be bigger or equal than zero,
    _check_acquire_date: The acquire date can't be less than the opening of the
    bank account or bigger than today,
    _check_uniq_restrict: Already exits an active checkbook by document type
    and bank account,
    _check_checkbook_range: The sequence is contained in other checkbook,
    _check_cant_talonary: The cant of checkbook can t be zero,
    _check_uniq_prefix: That prefix was already defined for another checkbook,
    """

    _name = 'df.finance.talonary'
    _description = "Talonary model for the use of financials documents"
    _order = 'company_talonary_id'
    _rec_name = 'prefix'

    def _cant_talonary(self, cr, uid, ids, name, arg, context=None):
        """
        This function _cant_talonary: Function that get the total of stubs
        can be used.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param name: not is used,
        @param arg: not is used,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary that contains the total of stubs
        can be used.
        """
        res = {}
        if context is None:
            context = {}
        for key in ids:
            obj_talonary = self.browse(cr, uid, key, context=context)
            if obj_talonary.number_start > obj_talonary.number_end:
                cant_talonary = 0
            else:
                cant_talonary = ((obj_talonary.number_end - \
                                  obj_talonary.number_start) // \
                                    obj_talonary.number_increment) + 1
            res[key] = cant_talonary
        return res

    def _remaining_stubs(self, cr, uid, ids, name, arg, context=None):
        """
        This function _remaining_stubs: Function that get the remaining
        of stubs.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param name: not is used,
        @param arg: not is used,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary that contains the remaining
        of stubs.
        """
        res = {}
        remaining_stubs = 0
        if context is None:
            context = {}
        for key in ids:
            obj_talonary = self.browse(cr, uid, key, context=context)
            if obj_talonary.number_end != 0:
                if obj_talonary.current_number != 0:
                    remaining_stubs = (obj_talonary.number_end - \
                                       obj_talonary.current_number) // \
                                       obj_talonary.number_increment
                else:
                    remaining_stubs = (obj_talonary.number_end - \
                                       obj_talonary.number_start) // \
                                       obj_talonary.number_increment + 1
            res[key] = remaining_stubs
        return res

    def onchange_cant_talonary(self, cr, uid, ids, number_start, number_end,
                             number_increment, context=None):
        """
        This onchange onchange_cant_talonary: Onchange that check the
        number_start, number_increment and number_end.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param number_start: is the start number of the stub,
        @param number_end: is the end number of the stub,
        @param number_increment: is the increment number of the stub,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary that contains the cant
        of stubs can be used.
        @exception1: type Error, is generate if the number_increment == 0.
        @exception2: type Error, is generate if the sum of number_start and
        number_increment is more than number_end.
        """
        if number_increment == 0:
            raise osv.except_osv(_('Error'),
                        _('The Increment Number has to be bigger than zero.'))
        if number_start > number_end:
            res = {'cant_talonary': -1}
        else:
            if number_start + number_increment > number_end:
                res = {'cant_talonary': -1}
                raise osv.except_osv(_('Error'),
                    _("Increase the number should not be greater than the "
                      "range defined for the sequence."))
            else:
                res = {'cant_talonary': ((number_end - number_start) // \
                                                        number_increment) + 1}
        return {'value': res}

    def onchange_company_id(self, cr, uid, ids, company_id, context=None):
        """
        This onchange onchange_company_id: Onchange does domain of the company
        bank account that has no children and is not closed.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param company_id: is the id of my company,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary that contains a 
        company bank account that has no children and is not closed.
        """
        res = {}
        if context is None:
            context = {}
        if company_id:
            company_obj = self.pool.get('res.company').browse(cr, uid,
                                                              company_id,
                                                              context=context)
            domain = [('partner_id', '=', company_obj.partner_id.id),
                      ('parent_id', '=', False),
                      ('close_account', '=', False)]
            res_partner_bank_ids = self.pool.get('res.partner.bank').search(cr,
                                                uid, domain, context=context)
            if res_partner_bank_ids:
                res['account_id'] = res_partner_bank_ids[0]

            return {'value': res, 'domain': {'account_id': domain}}

    def onchange_account_modificator(self, cr, uid, ids, document_type_id,
                                     context=None):
        """
        This onchange onchange_account_modificator: Onchange in
        depending on selected document shows or hides the bank account field.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param document_type_id: is the document type,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary whit a field that in depending
        on selected document shows or hides the bank account field.
        """
        res = {}
        if context is None:
            context = {}
        res['type_doc'] = False
        if document_type_id:
            obj_type = self.pool.get('df.finance.document.type').\
                            browse(cr, uid, document_type_id, context=context)
            if obj_type.type in DOCUMENT_GROUP['cash']:
                if obj_type.type == DOCUMENT_GROUP['cash'][4] or\
                                obj_type.type == DOCUMENT_GROUP['cash'][5]:
                    res['invisible_account'] = True
                    res['required_account'] = True
                else:
                    res['account_id'] = None
                    res['invisible_account'] = False
                    res['required_account'] = False
            if obj_type.type in ['check', 'change_letter', 'be_payment']:
                    res['type_doc'] = True
        return {'value': res}

    def onchange_check_acquire_date(self, cr, uid, ids, acquire_date,
                                    context=None):
        """
        This onchange onchange_check_acquire_date: Onchange that 
        validate the acquire date of stub.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param acquire_date: is the stub acquire date,
        @param context: context arguments, like lang, time zone
        @return: Returns a dictionary whit a field that in depending
        on selected document shows or hides the bank account field.
        """
        if context is None:
            context = {}
        if acquire_date:
            today = datetime.strftime(datetime.today(), '%Y-%m-%d')
            if acquire_date > today:
                raise osv.except_osv(_('Error'), _("The acquire date ") +
                                                 _("can't bigger than today."))

    _columns = {
        'invisible_account': fields.boolean('Invisible Account',
                                            invisible=True, store=False),
        'required_account': fields.boolean('Required Account',
                                           invisible=True, store=False),
        'active': fields.boolean('Active'),
        'prefix': fields.char('Prefix', size=64, required=True,
                           help="Prefix value of the record for the sequence"),
        'suffix': fields.char('Suffix', size=64,
                           help="Suffix value of the record for the sequence"),
        'number_start': fields.integer('Start Number',
                        required=True, help="Start number of this checkbook"),
        'current_number':  fields.integer('Current Number', readonly=True,
                                       help="Next number of this sequence"),
        'number_increment': fields.integer('Increment Number', required=True,
                           help="The next number of the sequence " +
                            "will be incremented by this number"),
        'padding': fields.integer('Number Padding', required=True,
                 help="OpenERP will automatically adds some '0' on the left" +
                 " of the 'Next Number' to get the required padding size."),
        'company_talonary_id': fields.many2one('res.company', 'Company',
                                               required=True,),
        'number_end': fields.integer('End Number', size=8,
                                          help="End number of this checkbook"),
        'account_id': fields.many2one('res.partner.bank', 'Company´s Account',
                                      help="Bank account to which you"
                                      " will attach the checkbook"),
        'document_type_id': fields.many2one('df.finance.document.type',
                                               'Document Type',
                                               help="Financial document type"
                                            " for establishing the checkbook"),
        'acquired_date': fields.date('Acquired Date',
                                     help="Date on which the checkbook"
                                     " is acquired"),
        'responsible': fields.reference('Responsible', [('res.users', 'User')],
                                        size=128),
        'cant_talonary': fields.function(_cant_talonary, method=True,
                        type='integer', string='Cant of stub', store=True),
        'remaining_stubs': fields.function(_remaining_stubs, method=True,
                        type='integer', string='Remaining Stub', store=True),
        'type_doc': fields.boolean('Type document', required=False,
                                   invisible=True, store=False)
    }

    _defaults = {
        'invisible_account': lambda self, cr, uid,
                                            context: False if
                                                    context and 'module' in
                                                    context and
                                                    context['module'] == 'cash'
                                                    else True,
        'active': True,
       'company_talonary_id': lambda s, cr, uid, c: s.pool.get('res.company').\
                             _company_default_get(cr, uid, 'df.talonary.model',
                                                                    context=c),
        'number_increment': 1,
        'number_start': 1,
        'current_number': 0,
        'padding': 0,
    }

    def fields_view_get(self, cr, user, view_id=None, view_type='form',
                        context=None, toolbar=False, submenu=False):
        """
        This function fields_view_get: Function that redefine the domain,
        string and values of some fields. 
        validate the acquire date of stub.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param user: the current user’s ID for security checks,
        @param view_id: view id,
        @param view_type: view type,
        @param context: context arguments, like lang, time zone
        @param toolbar: toolbar,
        @param submenu: submenu,
        @return: Returns a dictionary whit the fields modified.
        """
        res = super(df_finance_talonary, self).fields_view_get(cr, user,
                                               view_id, view_type, context,
                                            toolbar=toolbar, submenu=submenu)
        if 'module' in context:
            doc = etree.XML(res['arch'])
            user_obj = self.pool.get('res.users').browse(cr, user,
                                                         user, context=context)
            list_ids = self.pool.get('res.partner.bank').search(cr,
                                user, [('partner_id', '=',
                                            user_obj.company_id.partner_id.id),
                                       ('close_account', '=', False),
                                       ('parent_id', '=', False)],
                                context=context)
            if view_type == 'form' and context['module'] != 'payment_request':
                domain = []
                flag = False
                if context['module'] == 'treasury':
                    list_aux = [var for var in \
                                DOCUMENT_GROUP[context['module']] if var !=\
                                        DOCUMENT_GROUP[context['module']][6]]
                    domain.append(('type', 'in', list_aux))
                    flag = True
                elif context['module'] == 'cash':
                    domain.append(('type', 'in',
                                   DOCUMENT_GROUP[context['module']]))
                    flag = True
                if flag:
                    res['fields']['document_type_id']['domain'] = domain

                if context['module'] == 'treasury':
                    doc.attrib['string'] = _("Treasury checkbook")
                elif context['module'] == 'cash':
                    doc.attrib['string'] = _("Cash checkbook")
                res['fields']['account_id']['selection'] = \
                                self.pool.get('res.partner.bank').name_get(cr,
                                                               user, list_ids,
                                                               context=context)

            if view_type == 'tree' and context['module'] != 'payment_order':
                if context['module'] == 'treasury':
                    doc.attrib['string'] = _("Treasury checkbooks")
                elif context['module'] == 'cash':
                    doc.attrib['string'] = _("Cash checkbooks")

            if view_type == 'search' and \
                                    context['module'] != 'payment_request':
                pool = self.pool.get('df.finance.document.type')
                if context['module'] == 'treasury':
                    doc.attrib['string'] = _("Treasury checkbooks")
                    type_ids = pool.search(cr, user, [('type', 'in',
                                               DOCUMENT_GROUP['treasury'])],
                                           context=context)
                    res['fields']['document_type_id']['selection'] = \
                                                            pool.name_get(cr,
                                                              user, type_ids,
                                                              context=context)
                elif context['module'] == 'cash':
                    doc.attrib['string'] = _("Cash checkbooks")
                    type_ids = pool.search(cr, user, [('type', 'in',
                                               DOCUMENT_GROUP['cash'])],
                                           context=context)
                    res['fields']['document_type_id']['selection'] = \
                                                            pool.name_get(cr,
                                                              user, type_ids,
                                                              context=context)
                res['fields']['account_id']['selection'] = \
                                self.pool.get('res.partner.bank').name_get(cr,
                                                               user, list_ids,
                                                               context=context)
            res['arch'] = etree.tostring(doc)
        return res

    def _check_talonary_rank(self, cr, uid, ids, context=None):
        for obj in self.browse(cr, uid, ids, context):
            end_number = obj.number_end
            start_number = obj.number_start
            if end_number < start_number and end_number != 0:
                return False
        return True

    def _check_start_number(self, cr, uid, ids, context=None):
        for obj in self.browse(cr, uid, ids, context):
            start_number = obj.number_start
            if start_number < 1:
                return False
        return True

    def _check_end_number_valid(self, cr, uid, ids, context=None):
        for checkbook in self.browse(cr, uid, ids, context):
            end_number = checkbook.number_end
            if checkbook.document_type_id.type not in ['check',
                         'change_letter', 'be_payment'] and end_number <= 0:
                return False
        return True

    def _check_increment_number(self, cr, uid, ids, context=None):
        for obj in self.browse(cr, uid, ids, context):
            increment_number = obj.number_increment
            if increment_number < 1:
                return False
        return True

    def _check_padding(self, cr, uid, ids, context=None):
        for obj in self.browse(cr, uid, ids, context):
            padding = obj.padding
            if padding < 0:
                return False
        return True

    def _check_acquire_date(self, cr, uid, ids, context=None):
        today = datetime.strftime(datetime.today(), '%Y-%m-%d')
        for obj in self.browse(cr, uid, ids, context):
            adquire_date = obj.acquired_date
            if obj.account_id:
                if adquire_date < obj.account_id.open_date:
                    return False
            if adquire_date > today:
                return False
        return True

    def _check_uniq_restrict(self, cr, uid, ids, context=None):
        checkbook = self.browse(cr, uid, ids[0], context)
        check = False
        domain = [('id', '!=', checkbook.id),
                  ('active', '=', checkbook.active),
                  ('active', '=', True)]

        if checkbook.account_id:
            domain.append(('account_id', '=', checkbook.account_id.id))
            check = True

        if checkbook.document_type_id:
            domain.append(('document_type_id', '=',
                                            checkbook.document_type_id.id))
            check = True
        if check:
            checkbook_ids = self.search(cr, uid, domain, context)
            if checkbook_ids:
                return False

        return True

    def _check_uniq_prefix(self, cr, uid, ids, context=None):
        checkbook = self.browse(cr, uid, ids[0], context)
        domain = [('id', '!=', checkbook.id),
                  ('prefix', '=', checkbook.prefix),
                  ('company_talonary_id', '=', checkbook.company_talonary_id.id),
                  ('document_type_id', '=', checkbook.document_type_id.id),
                  '|', ('active', '=', True), ('active', '=', False)]
        checkbook_ids = self.search(cr, uid, domain, context)
        if len(checkbook_ids) > 0:
            return False
        return True

    def _check_checkbook_range(self, cr, uid, ids, context=None):
        checkbook = self.browse(cr, uid, ids[0], context)

        domain = ['|', ('active', '=', True), ('active', '=', False),
                  ('id', '!=', checkbook.id),
                  ('prefix', '=', checkbook.prefix)]

        if checkbook.document_type_id:
            if checkbook.document_type_id.type in ['check', 'change_letter',
                                                                'be_payment']:
                domain.extend([('account_id', '=', checkbook.account_id.id),
                     ('document_type_id', '=', checkbook.document_type_id.id)])

                checkbook_ids = self.search(cr, uid, domain, context)
                if checkbook_ids:
                    checkbooks = self.read(cr, uid, checkbook_ids,
                                       ['number_start', 'number_end'], context)
                    for record in checkbooks:
                        range_list = range(record['number_start'],
                                                      record['number_end'] + 1)
                        if checkbook.number_start in range_list or \
                           checkbook.number_end in range_list:
                            return False

        return True

    def _check_cant_talonary(self, cr, uid, ids, context=None):
        for obj in self.browse(cr, uid, ids, context):
            cant_talonary = obj.cant_talonary
            if cant_talonary < 0 and cant_talonary != -1:
                return False
        return True

    _constraints = [
                    (_check_talonary_rank,
                    'The End number has to be bigger than Start Number.',
                    ['number_end']),
                    (_check_start_number,
                    'The Start number has to be bigger than zero.',
                    ['number_start']),
                    (_check_end_number_valid,
                     'The End number has to be bigger or equal than ' +
                    'zero.',
                    ['number_end']),
                    (_check_increment_number,
                     'The Increment Number has to be bigger than zero.',
                    ['number_increment']),
                    (_check_padding,
                     'The Padding has to be bigger or equal than zero.',
                    ['padding']),
                    (_check_acquire_date,
                     "The acquire date can't be less than the opening of the "
                     "bank account or bigger than today.",
                    ['acquire_date']),
                    (_check_uniq_restrict,
                     "Already exits an active checkbook by document type and "
                     "bank account!",
                    ['active', 'account_id', 'document_type_id']),
                    (_check_checkbook_range,
                     'The sequence is contained in other checkbook!',
                    ['number_start', 'number_end']),
                    (_check_cant_talonary,
                     'The cant of checkbook can t be zero.',
                    ['cant_talonary']),
                    (_check_uniq_prefix,
                     'That prefix was already defined for another checkbook.',
                    ['prefix']),
    ]

    def init(self, cr):
        """
        This function init: Function that Initializes the stub sequence. 
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        """
        return
        cr.execute("""
            SELECT indexname FROM pg_indexes WHERE indexname =
            'ir_sequence_unique_code_company_id_idx'""")
        if not cr.fetchone():
            cr.execute("""
                CREATE UNIQUE INDEX ir_sequence_unique_code_company_id_idx
                ON df_finance_talonary (lower(prefix),company_talonary_id,document_type_id,COALESCE(account_id,-1))""")

    def _create_sequence(self, cr, uid, id_, number_increment, number_start,
                                  number_end):
        """
        This function _create_sequence: Function that create a stub sequence.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param id_: id,
        @param number_increment: number increment,
        @param number_start: number start,
        @param number_end: number end,
        """
        assert isinstance(id_, (int, long))
        sql = ""
        obj = self.browse(cr, uid, id_)
        end_number = obj.number_end
        if number_end == 1 and number_start == 1:
            raise osv.except_osv(_('Error'), _("The number start and ") +
                                          _("the number end can't be both 1."))
        else:
            if end_number > 0:
                sql = "CREATE SEQUENCE df_talonary_%03d INCREMENT BY %%s START \
                        WITH %%s MAXVALUE %%s" % id_
                cr.execute(sql, (number_increment, number_start, number_end))
            else:
                sql = "CREATE SEQUENCE df_talonary_%03d INCREMENT BY %%s START \
                        WITH %%s" % id_
                cr.execute(sql, (number_increment, number_start))

    def _drop_sequence(self, cr, ids):
        """
        This function _drop_sequence: Function that Drop the PostreSQL
        sequence if it exists.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param ids: list of id,
        """
        ids = ids if isinstance(ids, (list, tuple)) else [ids]
        assert all(isinstance(i, (int, long)) for i in ids), \
            "Only ids in (int, long) allowed."
        names = ','.join('df_talonary_%03d' % i for i in ids)

        # RESTRICT is the default; it prevents dropping the sequence if an
        # object depends on it.
        cr.execute("DROP SEQUENCE IF EXISTS %s RESTRICT " % names)

    def _alter_sequence(self, cr, id_, number_increment, number_start,
                            number_end):
        """
        This function _alter_sequence: Function that Alter a
        PostreSQL sequence.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param id_: id,
        @param number_increment: number increment,
        @param number_start: number start,
        @param number_end: number end,
        """
        assert isinstance(id_, (int, long))
        if number_end == 1 and number_start == 1:
            raise osv.except_osv(_('Error'), _("The number start and ") +
                                         _("the number end can't be both 1."))
        else:
            if number_end > 0:
                cr.execute("""
                  ALTER SEQUENCE df_talonary_%03d INCREMENT BY %%s RESTART WITH
                                     %%s MAXVALUE %%s
                    """ % id_, (number_increment, number_start, number_end))
            else:
                cr.execute("""
                  ALTER SEQUENCE df_talonary_%03d INCREMENT BY %%s RESTART WITH
                                     %%s
                    """ % id_, (number_increment, number_start))

    def create(self, cr, uid, values, context=None):
        values = self._add_missing_default_values(cr, uid, values, context)
        values['id'] = super(df_finance_talonary, self).create(cr, uid, values,
                                    context)
        self._create_sequence(cr, uid, values['id'],
                            values['number_increment'], values['number_start'],
                            values['number_end'])
        return values['id']

    def unlink(self, cr, uid, ids, context=None):
        """Controlling the removal of a book associated with a
        financial document. """
        doc_ids = self.pool.get('df.finance.document').search(cr, uid,
                                 [('talonary_id', 'in', ids)], context=context)
        if doc_ids:
            raise osv.except_osv(_("Error"),
                             _("You can not delete this checkbook because ") +\
                             _("it is associated to a financial document."))
        else:
            super(df_finance_talonary, self).unlink(cr, uid, ids, context)
            self._drop_sequence(cr, ids)
        return True

    def write(self, cr, uid, ids, values, context=None):
        if context is None:
            context = {}
            """Verify that you're not turning off the book. """
        if 'active' in values and values['active'] == False:
            obj = self.browse(cr, uid, ids[0], context=context)
            """Search all q are not active for the same
            document type and bank account. """
            list_ids = self.search(cr, uid, [('id', '!=', ids[0]),
                                        ('active', '=', False),
                                        ('document_type_id', '=',
                                                obj.document_type_id.id),
                                        ('account_id', '=',
                                                obj.account_id.id)])
            super(df_finance_talonary, self).write(cr, uid, ids, values,
                                                          context=context)
            """Enables the stub that happen to being disabled."""
            for list_id in list_ids:
                if list_id > ids[0]:
                    return super(df_finance_talonary, self).write(cr, uid,
                                                                  list_id,
                                                           {'active': True},
                                                           context=context)
        """If you already have defined the number of start and end and take
        the next value of the sequence is terminated
        otherwise setean these values. """
        if 'current_number' in context:
            return super(df_finance_talonary, self).write(cr, uid, ids, values,
                                                          context=context)
        else:
            if not isinstance(ids, (list, tuple)):
                ids = [ids]
            super(df_finance_talonary, self).write(cr, uid, ids, values,
                                                   context=context)
            rows = self.read(cr, uid, ids, ['number_increment', 'number_start',
                                            'number_end'], context=context)
            for row in rows:
                i = values.get('number_increment', row['number_increment'])
                n = values.get('number_start', row['number_start'])
                s = values.get('number_end', row['number_end'])
                self._alter_sequence(cr, row['id'], i, n, s)
        return True

    def _interpolate(self, s, d):
        if s:
            return s % d
        return  ''

    def _interpolation_dict(self):
        t = time.localtime()  # Actually, the server is always in UTC.
        return {
            'year': time.strftime('%Y', t),
            'month': time.strftime('%m', t),
            'day': time.strftime('%d', t),
            'y': time.strftime('%y', t),
            'doy': time.strftime('%j', t),
            'woy': time.strftime('%W', t),
            'weekday': time.strftime('%w', t),
            'h24': time.strftime('%H', t),
            'h12': time.strftime('%I', t),
            'min': time.strftime('%M', t),
            'sec': time.strftime('%S', t),
        }

    def _next(self, cr, uid, seq_ids, context=None):
        """
        This function _next: Function that Prepare the next value
        in the sequence.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param seq_ids: sequence ids,
        @param context: context arguments, like lang, time zone
        @return: Returns the next value in the sequence.
        """
        if not seq_ids:
            return False
        if context is None:
            context = {}
        force_company = context.get('force_company')
        if not force_company:
            force_company = self.pool.get('res.users').browse(cr, uid, uid).\
                                    company_id.id
        sequences = self.read(cr, uid, seq_ids, ['number_start', 'number_end',
                                                'prefix', 'suffix', 'padding',
                                                'company_talonary_id',
                                                'number_increment',
                                                'document_type_id',
                                                'account_id'])
        preferred_sequences = [s for s in sequences if s['company_talonary_id']
                             and s['company_talonary_id'][0] == force_company]
        seq = preferred_sequences[0] if preferred_sequences else sequences[0]
        cr.execute("SELECT nextval('df_talonary_%03d')" % seq['id'])
        seq['number_start'] = cr.fetchone()
        if seq['number_start']:
            context['current_number'] = True
            self.write(cr, uid, seq_ids, {'current_number':\
                                          seq['number_start'][0]},
                       context=context)
        if (seq['number_start'][0] + seq['number_increment']) \
         > seq['number_end'] and seq['number_end'] != 0:
            self.write(cr, uid, seq_ids, {'active': False}, context=context)
        d = self._interpolation_dict()
        interpolated_prefix = self._interpolate(seq['prefix'], d)
        interpolated_suffix = self._interpolate(seq['suffix'], d)
        return interpolated_prefix + '%%0%sd' % seq['padding'] %\
                                      seq['number_start'] + interpolated_suffix

    def next_by_id(self, cr, uid, ids, sequence_id, context=None):
        """
        This function next_by_id: Function that draw an interpolated string
        using the specified sequence.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param context: context arguments, like lang, time zone
        @return: Returns the draw an interpolated string
        using the specified sequence.
        """
        if context is None:
            context = {}
        self.check_read(cr, uid)
        company_ids = self.pool.get('res.company').search(cr, uid, [],
                                order='company_id', context=context) + [False]
        id_list = self.search(cr, uid, ['&', ('id', '=', sequence_id),
                                ('company_talonary_id', 'in', company_ids)])
        return self._next(cr, uid, id_list, context)

    def get_id(self, cr, uid, sequence_code_or_id, code_or_id='id',
                                                                 context=None):
        """ Draw an interpolated string using the specified sequence.

        The sequence to use is specified by the ``sequence_code_or_id``
        argument, which can be a code or an id (as controlled by the
        ``code_or_id`` argument. This method is deprecated.
        """
        # TODO: bump up to warning after 6.1 release
        _logger.debug("ir_sequence.get() and ir_sequence.get_id() " +
                                                            "are deprecated. "
            "Please use ir_sequence.next_by_code() or" +
                                                  " ir_sequence.next_by_id().")
        if code_or_id == 'id':
            return self.next_by_id(cr, uid, sequence_code_or_id, context)

df_finance_talonary()


class tal_res_partner_bank(osv.osv):
    """This class is redefined to control the removal of an item
    associated with a checkbook."""
    _name = 'res.partner.bank'
    _inherit = 'res.partner.bank'

    def unlink(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        pool_tal = self.pool.get('df.finance.talonary')
        tal_ba_ids = pool_tal.search(cr, uid, [('account_id', 'in', ids)],
                                     limit=1)
        if tal_ba_ids:
            raise osv.except_osv(_('Invalid action !'), _('You can not ') +
               _("delete this bank account because it is associated with a ") +
               _('checkbook'))
        return super(tal_res_partner_bank, self).unlink(cr, uid, ids,
                                                        context=context)

tal_res_partner_bank()


class tal_res_company_inherit(osv.osv):
    """This class is redefined to control the removal of an item
    associated with a checkbook."""
    _name = 'res.company'
    _inherit = 'res.company'

    def unlink(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        pool_tal = self.pool.get('df.finance.talonary')
        tal_comp_ids = pool_tal.search(cr, uid,
                                  [('company_talonary_id', '=', ids)], limit=1)
        if tal_comp_ids:
            raise osv.except_osv(_("Invalid action !"),
                        _("You can not delete this company because it ") +
                        _("is associated with a checkbook."))
        return super(tal_res_company_inherit, self).unlink(cr, uid, ids,
                                                           context=context)

tal_res_company_inherit()


class tal_res_users_inherit(osv.osv):
    """This class is redefined to control the removal of an item
    associated with a checkbook."""
    _name = 'res.users'
    _inherit = 'res.users'

    def unlink(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        for obj_id in ids:
            pool_tal = self.pool.get('df.finance.talonary')
            compare = 'res.users,' + str(obj_id)
            tal_responsible_ids = pool_tal.search(cr, uid,
                                      [('responsible', '=', compare)], limit=1)
            if tal_responsible_ids:
                raise osv.except_osv(_("Invalid action !"),
                            _("You can not delete this user because it ") +
                            _("is associated with a checkbook."))
        return super(tal_res_users_inherit, self).unlink(cr, uid, ids,
                                                         context=context)

tal_res_users_inherit()


class tal_res_partner_address_inherit(osv.osv):
    """This class is redefined to control the removal of an item
    associated with a checkbook."""
    _name = 'res.partner.address'
    _inherit = 'res.partner.address'

    def unlink(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        for obj_id in ids:
            pool_tal = self.pool.get('df.finance.talonary')
            compare = 'res.partner.address,' + str(obj_id)
            tal_responsible_ids = pool_tal.search(cr, uid,
                                      [('responsible', '=', compare)], limit=1)
            if tal_responsible_ids:
                raise osv.except_osv(_("Invalid action !"),
                            _("You can not delete this contact because it ") +
                            _("is associated with a checkbook."))
        return super(tal_res_partner_address_inherit, self).unlink(cr, uid,
                                                          ids, context=context)

tal_res_partner_address_inherit()
