# -*- coding: utf-8 -*-
'''
Created on Oct 21, 2012

@author: underworld
'''
from datetime import date, time, datetime
from osv import fields, osv
from tools.translate import _
import string

DOCUMENT_TYPES = {}
APPROVAL_DOCUMENT_STATES = []
APPROVAL_DOCUMENT_REGISTRY = {}

def register_approval_document(document_type, **args):
    global DOCUMENT_TYPES, APPROVAL_DOCUMENT_STATES, APPROVAL_DOCUMENT_REGISTRY

    if not document_type in APPROVAL_DOCUMENT_REGISTRY:
        APPROVAL_DOCUMENT_REGISTRY[document_type] = args

    return APPROVAL_DOCUMENT_REGISTRY

def _document_type_get(self, cr, uid, context=None):
    global DOCUMENT_TYPES, APPROVAL_DOCUMENT_REGISTRY

    for reg in APPROVAL_DOCUMENT_REGISTRY:
        if 'registry_func' in APPROVAL_DOCUMENT_REGISTRY[reg]:
            fn = APPROVAL_DOCUMENT_REGISTRY[reg]['registry_func']
            data = fn(cr, uid, context=context)
            if isinstance(data, tuple):
                data = [data]
            if isinstance(data, list):
                for d in data:
                    if isinstance(d, tuple) and len(d) == 2 and not d[0] in DOCUMENT_TYPES:
                        DOCUMENT_TYPES[d[0]] = d[1]

    return DOCUMENT_TYPES and [(d, DOCUMENT_TYPES[d]) for d in DOCUMENT_TYPES] or [('unknow', _('Unknow Document'))]


class df_approval_committee_member(osv.osv):
    _name = 'df.approval.committee.notify'
    _description = ''

    def onchange_member_user(self, cr, uid, _, approve_user_id, cargo_name, context=None):
        """
            :param self: The object pointer
            :param cr: the current row, from the database cursor,
            :param uid: the current user,
            :param _: List of IDs,
            :approve_user_id : ID of the employee selected,
            :param context: A standard dictionary for contextual values
        """
        cargo_employee_id = False
        if approve_user_id:
            approve_user = self.pool.get('hr.employee').browse(cr, uid, approve_user_id, context=context)
            cargo_employee_id = approve_user.job_id.id

        domain = cargo_name and [('job_id', '=', cargo_name)] or []

        return {'value': {'member_job_id': cargo_employee_id}, 'domain': {'member_id': domain}}

    def onchange_member_job(self, cr, uid, ids, approve_user_id='', cargo_employee_id='', document_type='unknow', context=None):
        approve_user_id = False
        if cargo_employee_id:
            cargo_employee = self.pool.get('hr.job').browse(cr, uid, cargo_employee_id, context=context)
            approve_users = [e.id for e in cargo_employee.employee_ids]
            approve_user_id = approve_users and approve_users[0] or False

        domain = cargo_employee_id and [('job_id', '=', cargo_employee_id)] or []

        if hasattr(self, '_inherit') and self._inherit and isinstance(self._inherit, (str, unicode)):
            domain.extend(self.onchange_document_type(cr, uid, _, document_type, context)['domain']['member_id'])

        return {'value': {'member_id': approve_user_id}, 'domain': {'member_id': domain}}

    def onchange_document_type(self, cr, uid, _, document_type, context=None):
        """
            @@param self: The object pointer
            @param cr: the current row, from the database cursor,
            @param uid: the current user,
            @param _: List of IDs,
            @responsible_id: ID of the employee selected,
            @param context: A standard dictionary for contextual values
        """

        if context is None:
            context = {}
        context['document_type'] = document_type

        if hasattr(self, '_inherit') and self._inherit and isinstance(self._inherit, (str, unicode)):
            model_obj = self.pool.get(self._inherit)
            member_ids = [instance.member_id.id
                            for instance in model_obj.browse(cr, uid,
                                model_obj.search(cr, uid, [('document_type', '=', document_type)], context=context),
                                context=context)]
            domain = {'member_id': [('resource_id.user_id', 'in', member_ids)]}

        return {'domain': domain}

    def _check_user(self, cr, uid, ids, context=None):
        employee_obj = self.browse(cr, uid, ids[0], context)
        user = employee_obj.member_id.resource_id.user_id
        if not user:
            return False
        return True

    _columns = {
        'document_type': fields.selection(_document_type_get, "Document Type", required=True),
        'member_id': fields.many2one('hr.employee', 'Member', required=True),
        'member_job_id': fields.related('member_id', 'job_id', type='many2one', relation='hr.job', string='Job'),
    }

    _defaults = {
        'document_type': lambda self, cr, uid, ctx = {}: ctx.get('document_type', 'unknow'),
    }

    _sql_constraints = [
        ('notify_user_doctype_uniq', 'unique (document_type, member_id)', _('The member and the document type must be unique !'))
    ]
    _constraints = [
        (_check_user, _('The employee must have an user assigned !'), ['member_id']),
    ]

df_approval_committee_member()

#
# class df_approval_committee_nofity(osv.osv):
#    _name = 'df.approval.committee.notity'
#    _description = ''
#
#    _inherit = 'df.approval.committee.member'
#
# df_approval_committee_nofity()


class df_approval_committee_approve(osv.osv):
    _name = 'df.approval.committee.approve'
    _description = ''

    _inherit = 'df.approval.committee.notify'

    _columns = {
        'member_approve_level': fields.integer('Approve Level', required=True),
        }
    
    _defaults = {  
        'member_approve_level': lambda *a: int(1)
        }

df_approval_committee_approve()


class df_approval_committee_act(osv.osv):
    _name = 'df.approval.committee.act'
    _description = ''

    _rec_name = 'number_'
    
    def _check_number(self, cr, uid, ids, context=None):
        obj = self.browse(cr, uid, ids[0], context=context)
        cr.execute('select count(*) from ' + self._table + ' where extract(year from emission_date) = %s and number_ = %s', (datetime.strptime(obj.emission_date, '%Y-%m-%d').year, obj.number_))
        return (cr.fetchone()[0] == 0)

    def _all_parties_approved(self, cr, uid, ids, field_name, args, context=None):
        """return true or false if all members of approval committee are approved the act"""

        result = {}
        for act in self.browse(cr, uid, ids, context=context):
            rejecteds = [approver.id for approver in act.approve_member_ids if not approver.approved] or []
            result[act.id] = (len(rejecteds) <= 0)
        return result

    def _all_parties_approved_search(self, cr, uid, obj, name, args, context=None):
        """return a list with the approval committee act criterias
           true or false if the approval committee act is approved or not
        """
        ids = self._all_parties_approved(cr, uid, self.search(cr, uid, [], context=context), name, args, context=context)
        left, operator, value = args[0]
        if operator == '=': operator = '=='
        result = [act_id for act_id, is_approved in ids.iteritems()
                                if isinstance(operator, (str, unicode)) and operator in ['==', '!=', '<>']
                                    and isinstance(value, bool)
                                    and eval('is_approved %s value' % (operator))] or []
        return [('id', 'in', result)]

    def _my_generated_number(self, cr, uid, context=None):
        """return the new proposal number for the approval act"""

        if context is None:
            context = {}

        mynumber = 0
        id = self.search(cr, uid, [('year_', '=', date.today().year), ('document_type', '=', context.get('document_type', 'unknow'))], limit=1, order="number_ desc")
        if id:
            mynumber = self.read(cr, uid, id, ['number_'], context=context)[0]['number_']

        return mynumber + 1
#        cr.execute('select coalesce(max(number_), 0) + 1 from ' + self._table + ' where extract(year from emission_date) = %s', (date.today().year,))
#        return cr.fetchone()[0] or 0

    def _my_year(self, cr, uid, ids, field_name, args, context=None):
        """return the act year"""

        result = {}
        for act in self.browse(cr, uid, ids, context=context):
            result[act.id] = datetime.strptime(act.emission_date, '%Y-%m-%d').year
        return result
    
    def _get_default_responsible(self, cr, uid, context=None):
        arg=[('user_id','=',uid)]
        employe_ids=self.pool.get('hr.employee').search(cr,uid,arg)
        return employe_ids and employe_ids[0] or False

         


    def _document_pending_state(self, cr, uid, ids, field_name, args, context=None):
        result = {}

        if context is None:
            context = {}

        for act in self.browse(cr, uid, ids, context=context):
            model_obj = self.pool.get(act.document_type)
            if (model_obj and hasattr(model_obj, '_defaults') and
                isinstance(model_obj._defaults, dict) and
                'pending_state' in model_obj._defaults.keys()):
                result[act.id] = model_obj._defaults['pending_state']
            else:
                result[act.id] = 'unknow'

        return result
    
    _columns = {
        'document_type': fields.selection(_document_type_get, "Document Type", required=True),
#        'document_type_related': fields.related('document_type', type='selection',string='Document Type'),
        'document_pending_state': fields.function(_document_pending_state, type='char', method=True, string='Document Type Pending State'),
        'year_': fields.function(_my_year, type='integer', method=True, store=True, required=True, string='Year'),
        'number_': fields.integer('Number', required=True),
        'responsible_id': fields.many2one('hr.employee', 'Responsible', required=True),
        'responsible_job_id': fields.related('responsible_id', 'job_id', type='many2one', relation='hr.job', string='Responsible Job'),
        'description': fields.text('Description'),
        'emission_date': fields.date('Emission Date'),
        'creation_date': fields.date('Creation Date'),
        'state': fields.selection([
                ('draft', 'Draft'),
                ('open', 'Open'),
                ('pending', 'Pending'),
                ('done', 'Done'),
            ], 'State', size=16, readonly=True,
            help='The state is set to \'Draft\', when a act is created.\
            \nIf the act is in progress the state is set to \'Open\'.\
            \nWhen the act is approved by all approval committee members, the state is set to \'Done\'.\
            \nIf the case needs to be reviewed then the state is set to \'Pending\'.'),
        'approved': fields.function(_all_parties_approved, fnct_search=_all_parties_approved_search, type='boolean', string='Approved', method=True),
    }

    _sql_constraints = [
        ('number_uniq1', 'unique (year_, number_, document_type)', _('The Act Number must be unique per document type in a Year!')),
#        ('approval_act_number_uniq2', 'unique (agreement_act_id, agreement_number)', 'The Agreeement number must be unique per Act!'),
    ]

#    _constraints = [
#        (_check_number, 'The Approval Committee Act number must be unique for each year ', ['emission_date','number_']),
#    ]

    _defaults = {
        'state': lambda *a: 'draft',
        'creation_date': lambda *a: date.today().strftime('%Y-%m-%d'),
        'emission_date': lambda *a: date.today().strftime('%Y-%m-%d'),
        'year_': lambda *a: date.today().year,
        'number_': _my_generated_number,
        'responsible_id': _get_default_responsible,
    }

    def onchange_responsible(self, cr, uid, _, responsible_id, responsible_job, context=None):
        """
            @@param self: The object pointer
            @param cr: the current row, from the database cursor,
            @param uid: the current user,
            @param _: List of IDs,
            @responsible_id: ID of the employee selected,
            @param context: A standard dictionary for contextual values
        """

        responsible_job_id = False
        if responsible_id:
            responsible = self.pool.get('hr.employee').browse(cr, uid, responsible_id, context=context)
            responsible_job_id = responsible.job_id.id

        domain = responsible_job and [('job_id', '=', responsible_job)] or []

        return {'value': {'responsible_job_id': responsible_job_id}, 'domain': {'responsible_id': domain}}

    def onchange_responsible_job(self, cr, uid, ids, responsible_id='', responsible_job_id='', context=None):
        responsible_id = False
        if responsible_job_id:
            responsible_job = self.pool.get('hr.job').browse(cr, uid, responsible_job_id, context=context)
            responsibles = [e.id for e in responsible_job.employee_ids]
            responsible_id = responsibles and responsibles[0] or False

        domain = responsible_job_id and [('job_id', '=', responsible_job_id)] or []

        return {'value': {'responsible_id': responsible_id}, 'domain': {'responsible_id': domain}}

    def action_open(self, cr, uid, ids, *args):
        """update the given approval committee act that are in draft or pending for review state to open for review and approval"""

        # obtain all opened act
        real_updte_ids = self.search(cr, uid, [('id', 'in', ids), ('state', 'in', ['draft', 'pending'])])
        if real_updte_ids:
            self.write(cr, uid, real_updte_ids, {'state': 'open'})
            return True
        return False

    def action_pending(self, cr, uid, ids, *args):
        """update the given approval committee act that are opened to pending for review state"""

        # obtain all opened act
        real_updte_ids = self.search(cr, uid, [('id', 'in', ids), ('state', '=', 'open')])
        if real_updte_ids:
            self.write(cr, uid, real_updte_ids, {'state': 'pending'})
            return True
        return False

    def action_done(self, cr, uid, ids, *args):
        """update the approval committee act state to done and also update each approved document acordintly with the agreement state"""

        # obtain all approved act
        real_updte_ids = [act_id for act_id, is_approved in self._all_parties_approved(cr, uid, ids, 'approved', []).iteritems() if is_approved] or []
        if real_updte_ids:
            self.write(cr, uid, real_updte_ids, {'state': 'done'})
            data_obj = self.pool.get('df.approval.committee.agreement')
            doc_obj = self.pool.get('df.approval.committee.document')
            # change the state of each approval document that have been approved to done
            try:
                data_ids = data_obj.search(cr, uid, [('act_id', 'in', real_updte_ids), ('approved', '=', True)])
                if data_ids:
                    data_ids = [agreement.document_id.id for agreement in data_obj.browse(cr, uid, data_ids)] or []
                    if data_ids:
                        doc_obj._take_decition(cr, uid, data_ids, 'approve')
            except Exception, e:
                pass
            # change the state of each proform that have not been approved to pending for review
            try:
                data_ids = data_obj.search(cr, uid, [('act_id', 'in', real_updte_ids), ('approved', '=', False)])
                if data_ids:
                    data_ids = [agreement.document_id.id for agreement in data_obj.browse(cr, uid, data_ids)] or []
                    if data_ids:
                        doc_obj._take_decition(cr, uid, data_ids, 'reject')
            except Exception, e:
                pass
            return True
        return False

    def create(self, cr, uid, vals, context=None):
        """ verify if exists any act that have not been approved yet """
        
        pending_act_ids = self.search(cr, uid, [('state', '!=', 'done'), ('document_type', '=', vals['document_type'])], context=context)
        if pending_act_ids:
            raise osv.except_osv(_('Act pending for approval'), _('Currently, exists act open or pending for approval related with this type of document and can not create another one until you close it.'))
        # call to parent method
        agreements_related = vals['agreement_ids'] and vals['agreement_ids'][0] or False
        if not agreements_related:
            raise osv.except_osv(_('No agreements related'), _('To create an act at least one agreement is required'))
            
        act_id = super(df_approval_committee_act, self).create(cr, uid, vals, context=context)
        # return the created id
        return act_id

    def write(self, cr, uid, ids, vals, context=None):
        """ Prevent the edition of approved act """
        
        approved_ids = self.search(cr, uid, [('state', '=', 'done'), ('id', 'in', ids)], context=context)
        if approved_ids:
            raise osv.except_osv(_('Act approved'), _('Currently, you are trying to update approved acts and that can not be possible.'))
        # call to parent method
        return super(df_approval_committee_act, self).write(cr, uid, ids, vals, context=context)

    def unlink(self, cr, uid, ids, context=None):
        """ Prevent the elimination of non approved act """

        approved_ids = self.search(cr, uid, [('state', 'in', ['open', 'done']), ('id', 'in', ids)], context=context)
        if approved_ids:
            raise osv.except_osv(_('Act approved'), _('Currently, you are trying to delete approved acts and that can not be possible.'))
        # call to parent method
        return super(df_approval_committee_act, self).unlink(cr, uid, ids, context=context)

df_approval_committee_act()


class df_approval_committee_act_notify(osv.osv):
    _name = 'df.approval.committee.act.notify'
    _description = ''

    _inherit = 'df.approval.committee.notify'

    _columns = {
        'act_id': fields.many2one('df.approval.committee.act', 'Act', required=True, ondelete='cascade')
    }

    def __init__(self, pool, cr):
        self._sql_constraints[0] = ('act_notify_user_doctype_uniq', 'unique (act_id, document_type, member_id)', _('The member and the document type for a notification must be unique per approval committee act!'))
        super(df_approval_committee_act_notify, self).__init__(pool, cr)

    def create(self, cr, uid, args, context=None):
        """
        verify if exists any act that have been approved
        """
        if args['act_id']:
            data_obj = self.pool.get('df.approval.committee.act')
            processed_act_ids = data_obj.search(cr, uid, [('id', '=', args['act_id']), ('state', '=', 'done')], context=context)
            if processed_act_ids:
                raise osv.except_osv(_('Act approved'), _('Currently, you are trying to update the notifies member of an approved act and that can not be possible.'))
        # call to parent method
        return super(df_approval_committee_act_notify, self).create(cr, uid, args, context)

    def unlink(self, cr, uid, ids, context=None):
        """
        verify if exists any act that have been approved
        """
        approved_data = self.read(cr, uid, ids, ['act_id'], context=context)
        approved_act_ids = [a['act_id'][0] for a in approved_data] or []
        if approved_act_ids:
            data_obj = self.pool.get('df.approval.committee.act')
            processed_act_ids = data_obj.search(cr, uid, [('id', 'in', approved_act_ids), ('state', '=', 'done')], context=context)
            if processed_act_ids:
                raise osv.except_osv(_('Act approved'), _('Currently, you are trying to delete the notifies member of an approved act and that can not be possible.'))
        # call parent method
        return super(df_approval_committee_act_notify, self).unlink(cr, uid, ids, context=context)

    def write(self, cr, uid, ids, vals, context=None):
        """
        verify if exists any act that have been approved
        """
        approved_data = self.read(cr, uid, ids, ['act_id'], context=context)
        approved_act_ids = [a['act_id'][0] for a in approved_data] or []
        if approved_act_ids:
            data_obj = self.pool.get('df.approval.committee.act')
            processed_act_ids = data_obj.search(cr, uid, [('id', 'in', approved_act_ids), ('state', '=', 'done')], context=context)
            if processed_act_ids:
                raise osv.except_osv(_('Act approved'), _('Currently, you are trying to update the approvals member of an approved act and that can not be possible.'))
        # call to parent method
        return super(df_approval_committee_act_notify, self).write(cr, uid, ids, vals, context=context)

df_approval_committee_act_notify()


class df_approval_committee_act_approve(osv.osv):
    _name = 'df.approval.committee.act.approve'
    _description = ''

    _inherit = 'df.approval.committee.approve'

    _columns = {
        'act_id': fields.many2one('df.approval.committee.act', 'Act', required=True, ondelete='cascade'),
        'act_year': fields.related('act_id', 'year_', type='integer', string='Act Year'),
        'act_number': fields.related('act_id', 'number_', type='integer', string='Act Number'),
        'act_responsible_id': fields.related('act_id', 'responsible_id', type='many2one', relation='hr.employee', string='Responsible'),
        'act_responsible_job_id': fields.related('act_id', 'responsible_id', 'job_id', type='many2one', relation='hr.job', string='Responsible Job'),
        'approved': fields.boolean('Approved', required=True),
        'approved_date': fields.date('Approved Date', readonly=True),
        'reviewed': fields.boolean('Reviewed', requiered=True),
        'reviewed_date': fields.date('Reviewed Date', readonly=True),
        'commend': fields.text('Commend'),
        }
    
    _sql_contraints = [
#        ('act_approve_level_uniq', 'unique (act_id, document_type, member_approve_level)', 'The Approved level must be unique per approval committee act Document Type!'),
        ]
    
    def __init__(self, pool, cr):
        self._sql_constraints[0] = ('act_approve_user_doctype_uniq', 'unique (act_id, document_type, member_id)', 'The Document type and the User that approve a approval committee act must be unique !')
#        self._sql_constraints[1] = ('act_approve_level_uniq', 'unique (act_id, document_type, member_approve_level)', 'The Approved level must be unique per approval committee act Document Type!')
        super(df_approval_committee_act_approve, self).__init__(pool, cr)
    
    def create(self, cr, uid, args, context=None):
        """
        Create an Act approve per approval committee member and add this to every
        agreement that don't have yet
        """
        if context is None:
            context = {}
            
        no_store_function = context.pop('no_store_function', False)
        # verify if exists any act that have been approved
        if args['act_id']:
            data_obj = self.pool.get('df.approval.committee.act')
            processed_act_ids = data_obj.search(cr, uid, [('id', '=', args['act_id']), ('state', '=', 'done')], context=context)
            if processed_act_ids:
                raise osv.except_osv(_('Act approved'), _('Currently, you are trying to add an approval member to an approved act and that can not be possible.'))
            # call to parent method
            approval_member_id = super(df_approval_committee_act_approve, self).create(cr, uid, args, context=context)
            # asign that member to all agreement of the act
            if args['member_id']:
                agreement_ids = []
                data_obj = self.pool.get('df.approval.committee.agreement.approve')
                data_ids = data_obj.search(cr, uid, [('member_id', '=', args['member_id'])], context=context)
                if data_ids:
                    data_ids = data_obj.read(cr, uid, data_ids, ['agreement_id'], context=context)
                    agreement_ids = [a['agreement_id'][0] for a in data_ids] or []
                data_obj = self.pool.get('df.approval.committee.agreement')
                agreement_ids = data_obj.search(cr, uid, [('id', 'not in', agreement_ids), ('act_id', '=', args['act_id'])])
                if agreement_ids:
                    for agreement_id in agreement_ids:
#                        try:
                            self.pool.get('df.approval.committee.agreement.approve').create(cr, uid, {
                                'document_type': args['document_type'],
                                'member_id': args['member_id'],
                                'member_approve_level': args['member_approve_level'],
                                'agreement_id': agreement_id,
                                'approved': False
                            }, context)
#                        except Exception, e:
#                            pass
            context.setdefault('no_store_function', no_store_function)
            # return create id
            return approval_member_id
        raise osv.except_osv(_('Missing Act'), _('You must supply an Act.'))

    def unlink(self, cr, uid, ids, context=None):
        """
        Remove any agreement approval of a delete approval committee act
        """
        if context is None:
            context = {}
            
        no_store_function = context.pop('no_store_function', False)
        approved_data = self.read(cr, uid, ids, ['act_id', 'member_id'], context=context)
        # verify if exists any act that have been approved
        approved_act_ids = [a['act_id'][0] for a in approved_data] or []
        if approved_act_ids:
            data_obj = self.pool.get('df.approval.committee.act')
            processed_act_ids = data_obj.search(cr, uid, [('id', 'in', approved_act_ids), ('state', '=', 'done')], context=context)
            if processed_act_ids:
                raise osv.except_osv(_('Act approved'), _('Currently, you are trying to delete the approvals member of an approved act and that can not be possible.'))
        # get all approved committee member that have to be removed
        approved_user_ids = [a['member_id'][0] for a in approved_data] or []
        result = super(df_approval_committee_act_approve, self).unlink(cr, uid, ids, context=context)
        # remove any approval member that have been remove from the act
        if result:
            data_obj = self.pool.get('df.approval.committee.agreement.approve')
            data_ids = data_obj.search(cr, uid, [('member_id', 'in', approved_user_ids), ('act_id', 'in', approved_act_ids)], context=context)
            if data_ids:
                data_obj.unlink(cr, uid, data_ids, context)
        context.setdefault('no_store_function', no_store_function)
        # return
        return result

    def write(self, cr, uid, ids, vals, context=None):
        """
        Remove old agreement approval member and create new one if its change
        """
        if context is None:
            context = {}
            
        no_store_function = context.pop('no_store_function', False)
        approved_data = self.read(cr, uid, ids, ['act_id', 'member_id'], context=context)
        # verify if exists any act that have been approved
        if 'act_id' in vals.keys():
            approved_act_ids = [a['act_id'][0] for a in approved_data] or []
            if approved_act_ids:
                data_obj = self.pool.get('df.approval.committee.act')
                processed_act_ids = data_obj.search(cr, uid, [('id', 'in', approved_act_ids), ('state', '=', 'done')], context=context)
                if processed_act_ids:
                    raise osv.except_osv(_('Act approved'), _('Currently, you are trying to update the approvals member of an approved act and that can not be possible.'))
        # update approvals member if needed
        if 'member_id' in vals.keys():
            approved_user_ids = [a['member_id'][0] for a in approved_data] or []
            data_obj = self.pool.get('df.approval.committee.agreement.approve')
            for approve_user_id in approved_user_ids:
                if approve_user_id != vals['member_id']:
#                    try:
                        data_ids = data_obj.search(cr, uid, [('agreement_id.act_id', '=', approved_data[0]['act_id'][0]), ('member_id', 'in', [approve_user_id])])
                        if data_ids:
                            data_obj.write(cr, uid, data_ids, {
                                'document_type': vals['document_type'],
                                'member_id': vals['member_id'],
                                'member_approve_level': vals['member_approve_level'],
                                'approved': False,
                                'reviewed': False
                            }, context=context)
#                    except Exception, e:
#                        pass
        context.setdefault('no_store_function', no_store_function)
        # call to parent method
        return super(df_approval_committee_act_approve, self).write(cr, uid, ids, vals, context)

    def approve(self, cr, uid, ids, context=None):
        """
        Precomputation for approving a approval committee act
        @param cr: the current row, from the database cursor,
        @param uid: the current user ID for security checks,
        @param ids: List of Act's IDs to approve
        @param context: A standard dictionary for contextual values
        @return: Value of action in dict
        """
        if context is None:
            context = {}
        context.update({'active_ids': ids})
        # obtain the view model
        data_obj = self.pool.get('ir.model.data')
        data_id = data_obj._get_id(cr, uid, 'df_approval_committee', 'df_approval_committee_act_approve_view')
        value = {}
        # retrieve the associated view
        view_id = False
        if data_id:
            view_id = data_obj.browse(cr, uid, data_id, context=context).res_id
        # create the respectie action wizard that must be launched
        for case in self.browse(cr, uid, ids):
            context.update({'active_id': case.id})
            value = {
                    'name': _('Approve Approval Committee Act'),
                    'view_type': 'form',
                    'view_mode': 'form,tree',
                    'res_model': 'df.approval.committee.act.approve.wizard',
                    'view_id': False,
                    'context': context,
                    'views': [(view_id, 'form')],
                    'type': 'ir.actions.act_window',
                    'target': 'new',
#                    'nodestroy': True
                    }
        return value

df_approval_committee_act_approve()


class df_approval_committee_agreement(osv.osv):
    _name = 'df.approval.committee.agreement'
    _description = ''

    _rec_name = 'number_'
    
    def _my_generated_number(self, cr, uid, context=None):
        """return the new proposal number for the approval agreement"""
        if context is None:
            context = {}
        mynumber = 0
        id = self.search(cr, uid, [('act_year', '=', date.today().year), ('document_type', '=', context.get('document_type', 'unknow'))], limit=1, order="number_ desc")
        if id:
            mynumber = self.read(cr, uid, id, ['number_'], context=context)[0]['number_']
        return mynumber + 1

    _columns = {
        'act_id': fields.many2one('df.approval.committee.act', 'Act', required=True, ondelete='cascade'),
        'document_type': fields.selection(_document_type_get, "Document Type", required=True),
        'act_number': fields.related('act_id', 'number_', type='integer', string='Act Number', store=True),
        'act_year': fields.related('act_id', 'year_', type='integer', string='Act Year', store=True),
        'number_': fields.integer('Agreement Number', required=True),
        'document_id': fields.many2one('df.approval.committee.document', 'Approval Document', required=True, ondelete='restrict', domain="[('is_ready_for_approval','=',True), ('document_type','=',parent.document_type)]"),
        'description': fields.text('Description'),
    }

    _defaults = {
        'document_type': lambda self, cr, uid, ctx = {}: ctx.get('document_type', 'unknow'),
        'number_': _my_generated_number,
    }

    def _renumber_by_unlink(self, cr, uid, args, context=None):
        """
        'act_id': ID of the approval committee act where the unlinked agreement are
        'agreement_number': Number of the agreement that was ereased
        """
        if args and args['act_id'] and args['number_']:
            cr.execute('update ' + self._table + 
                       ' set number_ = number_ - 1 '\
                       ' where act_id = %s and number_ >= %s',
                        (args['act_id'], args['number_']))

    def create(self, cr, uid, vals, context=None):
        # verify if exists any act that have been approved
        if vals['act_id']:
            data_obj = self.pool.get('df.approval.committee.act')
            processed_act_ids = data_obj.search(cr, uid, [('id', '=', vals['act_id']), ('state', '=', 'done')], context=context)
            if processed_act_ids:
                raise osv.except_osv(_('Act approved'), _('Currently, you are trying to add an agreement to an approved act and that can not be possible.'))
        # call to parent method
        agreement_id = super(df_approval_committee_agreement, self).create(cr, uid, vals, context=context)
        # return the create id
        return agreement_id

    def unlink(self, cr, uid, ids, context=None):
        # verify if exists any act that have been approved
        approved_data = self.read(cr, uid, ids, ['act_id', 'number_'], context=context)
        approved_act_ids = [a['act_id'][0] for a in approved_data] or []
        if approved_act_ids:
            data_obj = self.pool.get('df.approval.committee.act')
            processed_act_ids = data_obj.search(cr, uid, [('id', 'in', approved_act_ids), ('state', '=', 'done')], context=context)
            if processed_act_ids:
                raise osv.except_osv(_('Act approved'), _('Currently, you are trying to delete an agreement of an approved act and that can not be possible.'))
        # call to parent method
        result = super(df_approval_committee_agreement, self).unlink(cr, uid, ids, context=context)
        # update agreement numbers
        for a in approved_data:
            self._renumber_by_unlink(cr, uid, {'act_id':a['act_id'][0], 'number_':a['number_']}, context=context)

    def write(self, cr, uid, ids, vals, context=None):
        # verify if exists any act that have been approved
        approved_data = self.read(cr, uid, ids, ['act_id'], context=context)
        approved_act_ids = [a['act_id'][0] for a in approved_data] or []
        if approved_act_ids:
            data_obj = self.pool.get('df.approval.committee.act')
            processed_act_ids = data_obj.search(cr, uid, [('id', 'in', approved_act_ids), ('state', '=', 'done')], context=context)
            if processed_act_ids:
                raise osv.except_osv(_('Act approved'), _('Currently, you are trying to update the agreement of an approved act and that can not be possible.'))
        # call to parent method
        return super(df_approval_committee_agreement, self).write(cr, uid, ids, vals, context=context)
    
    def detail(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        context.update({'active_ids': ids})
        
        document_id = self.browse(cr, uid, ids[0], context=context).document_id.id
        related_document = self.pool.get('df.approval.committee.document').browse(cr, uid, document_id, context=context)
        model = related_document.document_type
        model_id = self.pool.get(model).search(cr, uid, [('document_id', '=', document_id)], context=context)
        
        for case in self.browse(cr, uid, ids):
            context.update({'active_id': case.id})
            value = {
                    'name': _('Related Document'),
                    'view_type': 'form',
                    'view_mode': 'form,tree',
                    'res_model': model,
                    'view_id': False,
                    'context': context,
                    'res_id': model_id[0],
                    'type': 'ir.actions.act_window',
                    'target': 'new',
#                    'nodestroy': True
                    }
        return value
    
    def show_detail(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        context.update({'active_ids': ids})
        # get the apropiated view model
        data_obj = self.pool.get('ir.model.data')
        data_id = data_obj._get_id(cr, uid, 'df_approval_committee', 'df_approval_committee_agreement_detail_view')
        value = {}
        # retrieve the view
        view_id = False
        if data_id:
            view_id = data_obj.browse(cr, uid, data_id, context=context).res_id
        # form the action wizard that must be trigered
        for case in self.browse(cr, uid, ids):
            context.update({'active_id': case.id})
            value = {
                    'name': _('Approval Committee Agreement'),
                    'view_type': 'form',
                    'view_mode': 'form,tree',
                    'res_model': 'df.approval.committee.agreement.wizard',
                    'view_id': False,
                    'context': context,
                    'views': [(view_id, 'form')],
                    'type': 'ir.actions.act_window',
                    'target': 'new',
                    }
        return value

df_approval_committee_agreement()


class df_approval_committee_agreement_approve(osv.osv):
    _name = 'df.approval.committee.agreement.approve'
    _description = ''

    _inherit = 'df.approval.committee.approve'

    def _is_approvable(self, cr, uid, ids, field_name, args, context=None):
        result = {}
        for approve in self.browse(cr, uid, ids, context=context):
            result[approve.id] = (approve.member_approve_level <= approve.agreement_id.approved_level)
        return result

    def _is_approvable_search(self, cr, uid, obj, name, args, context=None):
        """
        return a list with the approval committee act agreement approve
        criterias true or false if the approver cant approve or not the agreement
        """
        ids = self._is_approvable(cr, uid, self.search(cr, uid, [], context=context), name, args, context=context)
        left, operator, value = args[0]
        if operator == '=': operator = '=='
        result = [approve_id for approve_id, is_approvable in ids.iteritems()
                                if isinstance(operator, (str, unicode)) and operator in ['==', '!=', '<>']
                                    and isinstance(value, bool)
                                    and eval('is_approvable %s value' % (operator))] or []
        return [('id', 'in', result)]

    _columns = {
        'agreement_id': fields.many2one('df.approval.committee.agreement', 'Agreement', required=True, ondelete='cascade'),
        'agreement_number': fields.related('agreement_id', 'number_', type='integer', string='Agreement Number'),
        'approved': fields.boolean('Approved', required=True),
        'approved_date': fields.date('Approved Date', readonly=True),
        'reviewed': fields.boolean('Reviewed', requiered=True),
        'reviewed_date': fields.date('Reviewed Date', readonly=True),
        'commend': fields.text('Commend'),
        'is_approvable': fields.function(_is_approvable, fnct_search=_is_approvable_search, type='boolean', string='Is approvable', method=True),
        # approval committee act related fields
        'act_id': fields.related('agreement_id', 'act_id', type='many2one', relation='df.approval.committee.act', string='Act', required=True),
        'act_number': fields.related('agreement_id', 'act_id', 'number_', type='integer', string='Act Number'),
        'act_year': fields.related('agreement_id', 'act_id', 'year_', type='integer', string='Act Year'),
        'act_responsible_id': fields.related('agreement_id', 'act_id', 'responsible_id', type='many2one', relation='hr.employee', string='Responsible'),
        'act_responsible_job_id': fields.related('agreement_id', 'act_id', 'responsible_id', 'job_id', type='many2one', relation='hr.job', string='Job'),
        'related_document_id': fields.related('agreement_id', 'document_id', 'name', type='char', size=64, string='Approval Document'),
        'related_document_type': fields.related('agreement_id', 'document_type', type='selection', selection=_document_type_get, size=64, string='Document Type'),
        # approval document related fields
        # 'approved_proform_number': fields.related('approved_agreement', 'agreement_proform_id', 'number', type='char', string='Proform Number'),
        # 'approved_proform_name': fields.related('approved_agreement', 'agreement_proform_id', 'name', type='char', string='Proform Name'),
        }
    
    _sql_constraints = [
#        ('agreement_approve_level_uniq', 'unique (agreement_id, document_type, member_approve_level)', 'The Approved level must be unique per approval committee act Document Type!')
        ]

    def __init__(self, pool, cr):
        self._sql_constraints[0] = ('agreement_approve_user_doctype_uniq', 'unique (agreement_id, document_type, member_id)', 'The Document type and the User that approve an approval committee agreement must be unique !')
#       self._sql_constraints[1] = ('agreement_approve_level_uniq', 'unique (agreement_id, document_type, member_approve_level)', 'The Approved level must be unique per approval committee act Document Type!')
        super(df_approval_committee_agreement_approve, self).__init__(pool, cr)

    def approve(self, cr, uid, ids, context=None):
        """
        Precomputation for approving a approval committee agreement
        @param cr: the current row, from the database cursor,
        @param uid: the current userâ€™s ID for security checks,
        @param ids: List of Agreement's IDs to approve
        @param context: A standard dictionary for contextual values
        @return: Value of action in dict
        """
        if context is None:
            context = {}
        context.update({'active_ids': ids})
        # get the apropiated view model
        data_obj = self.pool.get('ir.model.data')
        data_id = data_obj._get_id(cr, uid, 'df_approval_committee', 'df_approval_committee_agreement_approve_view')
        value = {}
        # retrieve the view
        view_id = False
        if data_id:
            view_id = data_obj.browse(cr, uid, data_id, context=context).res_id
        # form the action wizard that must be trigered
        for case in self.browse(cr, uid, ids):
            context.update({'active_id': case.id})
            value = {
                    'name': _('Approve Approval Committee Agreement'),
                    'view_type': 'form',
                    'view_mode': 'form,tree',
                    'res_model': 'df.approval.committee.agreement.approve.wizard',
                    'view_id': False,
                    'context': context,
                    'views': [(view_id, 'form')],
                    'type': 'ir.actions.act_window',
                    'target': 'new',
#                    'nodestroy': True
                    }
        return value
    
    def detail(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        context.update({'active_ids': ids})
        
        document_id = self.browse(cr, uid, ids[0], context=context).agreement_id.document_id.id
        related_document = self.pool.get('df.approval.committee.document').browse(cr, uid, document_id, context=context)
        model = related_document.document_type
        model_id = self.pool.get(model).search(cr, uid, [('document_id', '=', document_id)], context=context)
        
        for case in self.browse(cr, uid, ids):
            context.update({'active_id': case.id})
            value = {
                    'name': _('Related Document'),
                    'view_type': 'form',
                    'view_mode': 'form,tree',
                    'res_model': model,
                    'view_id': False,
                    'context': context,
                    'res_id': model_id[0],
                    'type': 'ir.actions.act_window',
                    'target': 'new',
                    }
        return value

df_approval_committee_agreement_approve()


class df_approval_committee_document(osv.osv):
    _name = 'df.approval.committee.document'
    _description = ''

    def _fields_get(self, cr, uid, ids, field_names, args, context=None):
        result = dict.fromkeys(ids, {'name': False, 'state': False})

        models_ioc = {}
        for document in self.browse(cr, uid, ids, context=context):
            if document.document_type in models_ioc.keys():
                models_ioc[document.document_type].append(document.id)
            else:
                models_ioc[document.document_type] = [document.id]

        for model, document_ids in models_ioc.iteritems():
            model_obj = self.pool.get(model)  # instancia del modelo que esta asociado al document
            model_field = model_obj._inherits[self._name]  # nombre del campo que hace referencia al modelo document

            for instance in model_obj.browse(cr, uid, model_obj.search(cr, uid, [(model_field, 'in', document_ids)], context=context), context=context):
                result[instance[model_field].id] = {'name': instance[model_obj._rec_name], 'state': instance.state}

        return result

    def _fields_get_search(self, cr, uid, obj, field_name, criterion, context=None):
        result = []

        for model in self.distinct_field_get(cr, uid, 'document_type', ''):
            model_obj = self.pool.get(model)  # instancia del modelo que esta asociado al document
            model_field = model_obj._inherits[self._name]  # nombre del campo que hace referencia al modelo document

            for instance in model_obj.browse(cr, uid, model_obj.search(cr, uid, criterion, context=context), context=context):
                result.append(instance[model_field].id)

        return [('id', 'in', result)]

    def _agreement2doc_get(self, cr, uid, ids, context=None):
        """ return the agreement's document references"""

        result = {}
        for agreement in self.pool.get('df.approval.committee.agreement').browse(cr, uid, ids, context=context):
            result[agreement.document_id.id] = True
        return result.keys()

#    def _approval_committee_ref_get(self, cr, uid, ids, field_names, args, context=None):
#        """return the year, the act number and the agreement number of a given document"""
#
#        result = {}
#        data_obj = self.pool.get('df.approval.committee.agreement')
#        for document_id in ids:
#            result[document_id] = {'ref_ctte_year': 0, 'ref_ctte_act': 0, 'ref_ctte_agre': 0, 'ref_ctte_lvel': 0}
#            data_id = data_obj.search(cr, uid, [('document_id', '=', document_id)], limit=1, order='act_year desc, act_number desc, number_ desc', context=context)
#            if data_id:
#                data_id = data_obj.read(cr, uid, data_id, ['act_year', 'act_number', 'number_', 'approved_level'], context=context)
#                result[document_id]['ref_ctte_year'] = data_id[0]['act_year']
#                result[document_id]['ref_ctte_act'] = data_id[0]['act_number']
#                result[document_id]['ref_ctte_agre'] = data_id[0]['number_']
#                result[document_id]['ref_ctte_lvel'] = data_id[0]['approved_level']
#        return result

    def _dictamen(self, cr, uid, ids, field, arg, context=None):
        """return all comments, related to the actual document"""

        result = {}
        comments = ''
        agree_obj = self.pool.get('df.approval.committee.agreement')
        
        for document_id in ids:
            data_ids = agree_obj.search(cr, uid, [('document_id', '=', document_id)], context=context)
            if data_ids != []:
                for agree_id in data_ids:
                    result[agree_id] = agree_obj.browse(cr, uid, agree_id, context=context).dictamen

        return result
    
    def _related_doc_number(self, cr, uid, ids, field, arg, context=None):
        pass
    
    def _get_date_field_value(self, cr, uid, ids, field, arg, context=None):
        res = {}
        for doc in self.browse(cr, uid, ids, context=context):
            res[doc.id] = False
            ioc_model = self.pool.get(str(doc.document_type))
            ioc_field = ioc_model._inherits[self._name]            
            ioc_ids = ioc_model.search(cr, uid, [(ioc_field, '=', doc.id)], context=context)
            
            data = ioc_model.read(cr, uid, ioc_ids[0], [doc.date_field], context=context)
            dat=datetime.strptime(data[doc.date_field], '%Y-%m-%d')
            res[doc.id] = dat
        return res
    
    def _get_date_field_value_search(self, cr, uid, obj, field_name, args, context=None):
       
        ids = self._get_date_field_value(cr, uid, self.search(cr, uid, [], context=context), field_name, args, context=context)
        left, operator, value = args[0]
        if operator == '=': operator = '=='
        if isinstance(value, (str, unicode)): value=datetime.strptime(value, '%Y-%m-%d')
        result = [doc_id for doc_id, date_field_value in ids.iteritems()
                                if isinstance(operator, (str, unicode)) and operator in ['==', '!=', '<>', '<', '>', '>=', '<='] and
                                    isinstance(value, datetime) and
                                    eval('date_field_value %s value' % (operator))] or []
        return [('id', 'in', result)]

    def _pending_for_approval(self, cr, uid, ids, field_name, args, context=None):
        """return true or false if the document is involved in agreement approval"""

        result = {}
        for doc in self.browse(cr, uid, ids, context=context):
            in_process_agreements = [agreement.id for agreement in doc.agreement_ids if agreement.act_id.state != 'done'] or []
            result[doc.id] = (len(in_process_agreements) > 0)
        return result

    def _pending_for_approval_search(self, cr, uid, obj, name, args, context=None):
        """return a list with the document criterias true or false
        if the document is involved in agreement approval
        """
        ids = self._pending_for_approval(cr, uid, self.search(cr, uid, [], context=context), name, args, context=context)
        left, operator, value = args[0]
        if operator == '=': operator = '=='
        result = [document_id for document_id, in_process in ids.iteritems()
                                if isinstance(operator, (str, unicode)) and operator in ['==', '!=', '<>']
                                    and isinstance(value, bool)
                                    and eval('in_process %s value' % (operator))] or []
        return [('id', 'in', result)]
    
    def _is_ready_for_approval(self, cr, uid, ids, field_name, args, context=None):
        result = {}
        for doc in self.browse(cr, uid, ids, context=context):
            ioc_model = self.pool.get(str(doc.document_type))
            ioc_field = ioc_model._inherits[self._name]            
            ioc_ids = ioc_model.search(cr, uid, [(ioc_field, '=', doc.id)], context=context)
            data = ioc_model.read(cr, uid, ioc_ids[0], ['state'], context=context)
            flag = doc.pending_state == data['state']
            result[doc.id] = (not doc.in_approval_process and flag)
        return result

    def _is_ready_for_approval_search(self, cr, uid, obj, name, args, context=None):
        ids = self._is_ready_for_approval(cr, uid, self.search(cr, uid, [], context=context), name, args, context=context)
        left, operator, value = args[0]
        if operator == '=': operator = '=='
        result = [document_id for document_id, is_done in ids.iteritems()
                                if isinstance(operator, (str, unicode)) and operator in ['==', '!=', '<>']
                                    and isinstance(value, bool)
                                    and eval('is_done %s value' % (operator))] or []
        return [('id', 'in', result)]

    _columns = {
        'name': fields.function(_fields_get, fnct_search=_fields_get_search, type='char', size=64, string="Name", multi='inherit_fields'),
        'state': fields.function(_fields_get, fnct_search=_fields_get_search, type='selection', string='State', multi='inherit_fields'),
        'document_type': fields.selection(_document_type_get, 'Document Type'),
        'pending_state': fields.char('Approval Pending State', size=64),
        'date_field': fields.char('Document Field Date', size=64),
        'date_field_value': fields.function(_get_date_field_value, fnct_search=_get_date_field_value_search, type='date', string="Date Field Value"),
        'in_approval_process': fields.function(_pending_for_approval, fnct_search=_pending_for_approval_search, type='boolean', string='In Approval Process', method=True, readonly=True),
        'is_ready_for_approval': fields.function(_is_ready_for_approval, fnct_search=_is_ready_for_approval_search, type='boolean', string='Ready for Approval', method=True, readonly=True),
        'agreement_ids': fields.one2many('df.approval.committee.agreement', 'document_id', 'Agreements'),
        'dictamen': fields.function(_dictamen, type='text', string='Dictamen', method=True, readonly=True),
        # 'approval_pending': fields.function(approval_pending_state_get, fnct_search=approval_pending_state_search, type='', string='', method=True),
        # committee reference
#        'ref_ctte_year': fields.function(_approval_committee_ref_get, type='integer', string='Act Year', method=True, readonly=True,
#            store={
#                'df.approval.committee.document': (lambda s, c, u, i, ctx={}: i, ['agreement_ids'], 10),
#                'df.approval.committee.agreement': (_agreement2doc_get, ['act_year', 'act_number', 'number_'], 10),
#            }, multi='committee_ref'),
#        'ref_ctte_act': fields.function(_approval_committee_ref_get, type='integer', string='Act Number', method=True, readonly=True,
#            store={
#                'df.approval.committee.document': (lambda s, c, u, i, ctx={}: i, ['agreement_ids'], 10),
#                'df.approval.committee.agreement': (_agreement2doc_get, ['act_year', 'act_number', 'number_'], 10),
#            }, multi='committee_ref'),
#        'ref_ctte_agre': fields.function(_approval_committee_ref_get, type='integer', string='Agreement Number', method=True, readonly=True,
#            store={
#                'df.approval.committee.document': (lambda s, c, u, i, ctx={}: i, ['agreement_ids'], 10),
#                'df.approval.committee.agreement': (_agreement2doc_get, ['act_year', 'act_number', 'number_'], 10),
#            }, multi='committee_ref'),
#        'ref_ctte_lvel': fields.function(_approval_committee_ref_get, type='integer', string='Approved Level', method=True, readonly=True,
#            store={
#                'df.approval.committee.document': (lambda s, c, u, i, ctx={}: i, ['agreement_ids'], 10),
#                'df.approval.committee.agreement': (_agreement2doc_get, ['approved_level'], 10),
#            }, multi='committee_ref'),
        }

    _defaults = {
        'pending_state': lambda self, cr, uid, context = {}: context.get('pending_state', '') or '',
    }

    def _take_decition(self, cr, uid, ids, decition, context=None):
        """invoke an apropiated action of the document for express approval committee's decition"""
        models_ioc = {}
        for document in self.browse(cr, uid, ids, context=context):
            if document.document_type in models_ioc.keys():
                models_ioc[document.document_type].append(document.id)
            else:
                models_ioc[document.document_type] = [document.id]

        for model, document_ids in models_ioc.iteritems():
            model_obj = self.pool.get(model)  # instancia del modelo que esta asociado al document
            model_field = model_obj._inherits[self._name]  # nombre del campo que hace referencia al modelo document

            model_ids = model_obj.search(cr, uid, [(model_field, 'in', document_ids)], context=context)

            method = '_'.join(['action', decition])
            if model_ids and hasattr(model_obj, method):
                fn = getattr(model_obj, method)
                fn(cr, uid, model_ids, context=context)

    def action_approve(self, cr, uid, ids, context=None):
        """must be implemented by descending classes and change the document's state

        The selected state must reflect that a document passed the approval committee success full
        and can continue his normal flow
        """
        pass

    def action_reject(self, cr, uid, ids, context=None):
        """must be implemented by descending classes and change the document's state

        The selected state must reflect that is needed to review the document before the
        committee will see again
        """
        pass

    def unlink(self, cr, uid, ids, context=None):
        """Prevent the elimination of a document"""

        unlink_ids = [doc.id for doc in self.browse(cr, uid, ids)
                                   if not doc.agreement_ids] or []

        if isinstance(ids, list) and set(ids).difference(unlink_ids):
            raise osv.except_osv(_('Approval Process'), \
                                 _("""Currently, you are trying to delete documents that are(was) either in approval process,
                                 rejected or approved and that can not be possible."""))

        # call to parent method
        return super(df_approval_committee_document, self).unlink(cr, uid, unlink_ids, context=context)

df_approval_committee_document()


class df_approval_committee_act_related(osv.osv):
    _inherit = 'df.approval.committee.act'
    


    def _get_default_approve_members(self, cr, uid, context=None):
        """initially add all configured approve members for a given document type"""

        if context is None:
            context = {}

        document_type = context.get('document_type', '')

        approvers = []

        member_obj = self.pool.get('df.approval.committee.approve')
        try:
            member_ids = member_obj.search(cr, uid, [('document_type', '=', document_type)], context=context)
            if member_ids:
                for member in member_obj.browse(cr, uid, member_ids, context=context):
                    approvers.append({
                            'document_type': member.document_type,
                            'member_id': member.member_id.id,
                            'member_approve_level': member.member_approve_level,
                            'member_job_id': member.member_job_id.id,
                            'reviewed': False,
                            'approved': False
                        })
        except Exception, e:
            pass

        return approvers

    def _get_default_notify_members(self, cr, uid, context=None):
        """initially add all configured notify members for a given document type"""

        if context is None:
            context = {}

        document_type = context.get('document_type', '')

        notifiers = []

        member_obj = self.pool.get('df.approval.committee.notify')
        try:
            member_ids = member_obj.search(cr, uid, [('document_type', '=', document_type)], context=context)
            if member_ids:
                for member in member_obj.browse(cr, uid, member_ids, context=context):
                    notifiers.append({
                            'document_type': member.document_type,
                            'member_id': member.member_id.id,
                            'member_job_id': member.member_job_id.id,
                        })
        except Exception, e:
            pass

        return notifiers

    def _get_default_agreements(self, cr, uid, context=None):
        """initially add all approve documents that are opened as agreement to the act"""

        if context is None:
            context = {}

        agreements = []
#        approvers = self._get_default_approve_members(cr, uid, context=context)

        try:
            # search the last agreement number for that type of document
            mynumber = 0
            agreement_obj = self.pool.get('df.approval.committee.agreement')
            id = agreement_obj.search(cr, uid, [('document_type', '=', context.get('document_type', 'unknow'))], limit=1, order="number_ desc", context=context)
            if id:
                mynumber = agreement_obj.read(cr, uid, id, ['number_'], context=context)[0]['number_']
            # search the document of the needed type that are not taked yet in process and generate an agreement for each one
            doc_obj = self.pool.get('df.approval.committee.document')
            dat=datetime.strptime(context.get('act_emission_date', False)+' 23:59:59', '%Y-%m-%d %H:%M:%S')
            domain = [
                      ('in_approval_process', '=', False),
                      ('document_type', '=', context.get('document_type', 'unknow')),
                      ('state', '=', context.get('pending_state', False)),
                      ('date_field_value', '<=', dat),
                      ]
           
            doc_ids = doc_obj.search(cr, uid, domain, context=context)
            if doc_ids:
                for doc in doc_obj.browse(cr, uid, doc_ids, context=context):
#                    if doc.state == doc.pending_state:
                        mynumber += 1
                        agreements.append({
                                'number_': mynumber,
                                'document_type': doc.document_type,
                                'document_id': doc.id,
                                'approved': False,
#                                'approve_member_ids': approvers,
                            })
        except Exception, e:
            e.message

        return agreements
    def _check_agreement_documents_duplicates(self,cr, uid,ids, context=None):
        for id in ids:
            documentos = []
            acta=self.browse(cr, uid, id, context)
            for agreement in acta.agreement_ids:
                if agreement.document_id in documentos:
                  return False
                documentos.append(agreement.document_id)

        return True
    
    def _check_agreement_date(self,cr, uid,ids, context=None):
        for id in ids:
            acta=self.browse(cr, uid, id, context)
            for agreement in acta.agreement_ids:
                if agreement.document_id.date_field_value > datetime.strptime(acta.emission_date, '%Y-%m-%d'):
                  return False
               
        return True
    _columns = {
        'approve_member_ids': fields.one2many('df.approval.committee.act.approve', 'act_id', 'Approvers', priority=1),
        'notify_member_ids': fields.one2many('df.approval.committee.act.notify', 'act_id', 'Notifiers', priority=5),
        'agreement_ids': fields.one2many('df.approval.committee.agreement', 'act_id', 'Agreements', priority=10),
    }
    _constraints = [(_check_agreement_documents_duplicates,"Can't save two or more agreements with the same document",['agreement_ids']),
                    (_check_agreement_date,"The act can not contain any document with date greater than the emission date of the act",['agreement_ids'])
                    ]

    _defaults = {
        'approve_member_ids': _get_default_approve_members,
        'notify_member_ids': _get_default_notify_members,
        'agreement_ids': _get_default_agreements,
    }
   
    def onchange_document_type(self, cr, uid, _, document_type, emission_date, context=None):
        """
            @@param self: The object pointer
            @param cr: the current row, from the database cursor,
            @param uid: the current user,
            @param _: List of IDs,
            @responsible_id: ID of the employee selected,
            @param context: A standard dictionary for contextual values
        """

        if context is None:
            context = {}
        context['document_type'] = document_type
        context['act_emission_date'] = emission_date

        model_obj = self.pool.get(document_type)
        if hasattr(model_obj, '_defaults') and 'pending_state' in model_obj._defaults.keys():
            context['pending_state'] = model_obj._defaults.get('pending_state', False)

        value = {
                'number_': self._my_generated_number(cr, uid, context=context),
                'approve_member_ids': self._get_default_approve_members(cr, uid, context=context),
                'notify_member_ids': self._get_default_notify_members(cr, uid, context=context),
                'agreement_ids': self._get_default_agreements(cr, uid, context=context),
            }

        model_obj = self.pool.get('df.approval.committee.approve')
        member_ids = model_obj.search(cr, uid, [('document_type', '=', document_type)], context=context)

        model_obj = self.pool.get('df.approval.committee.notify')
        member_ids1 = model_obj.search(cr, uid, [('document_type', '=', document_type)], context=context)

        ctx = {
                'approve_member_ids': {'document_type': context.get('document_type')},
                'notify_member_ids': {'document_type': context.get('document_type')},
                'agreement_ids': {'pending_state': context.get('pending_state', False), 'document_type': context.get('document_type')},
            }

        domain = {
                'approve_member_ids': [('document_type', '=', document_type), ('member_id', 'in', member_ids)],
                'notify_member_ids': [('document_type', '=', document_type), ('member_id', 'in', member_ids1)],
            }

        return {'value': value, 'context': ctx}

df_approval_committee_act_related()


class df_approval_committee_agreement_related(osv.osv):
    _inherit = 'df.approval.committee.agreement'

    def _get_default_approve_members(self, cr, uid, context=None):
        """initially add all configured approve members for a given document type"""

        if context is None:
            context = {}

        return context.get('approve_member_ids', False)
#        document_type = context.get('document_type', 'unknow')
#
#        approvers = []
#
#        member_obj = self.pool.get('df.approval.committee.approve')
#        try:
#            member_ids = member_obj.search(cr, uid, [('document_type', '=', document_type)], context=context)
#            if member_ids:
#                for member in member_obj.browse(cr, uid, member_ids, context=context):
#                    approvers.append({
#                            'document_type': member.document_type,
#                            'member_id': member.member_id.id,
#                            'member_approve_level': member.member_approve_level,
#                            'member_job_id': member.member_job_id.id,
#                            'reviewed': False,
#                            'approved': False
#                        })
#        except Exception, e:
#            pass
#
#        return approvers

    def _all_parties_approved(self, cr, uid, ids, field_name, args, context=None):
        result = {}
        for agreement in self.browse(cr, uid, ids, context=context):
            rejecteds = [approve.id for approve in agreement.approve_member_ids if not approve.approved] or []
            result[agreement.id] = (len(rejecteds) <= 0)
        return result

    def _all_parties_approved_search(self, cr, uid, obj, name, args, context=None):
        """
        return a list with the approval committee act agreement
        criterias true or false if the approval committee act agreement is approved or not
        """
        ids = self._all_parties_approved(cr, uid, self.search(cr, uid, [], context=context), name, args, context=context)
        left, operator, value = args[0]
        if operator == '=': operator = '=='
        result = [agreement_id for agreement_id, is_approved in ids.iteritems()
                                if isinstance(operator, (str, unicode)) and operator in ['==', '!=', '<>'] and
                                    isinstance(value, bool) and
                                    eval('is_approved %s value' % (operator))] or []
        return [('id', 'in', result)]

    def _approved_level(self, cr, uid, ids, field_name, args, context=None):
        result = {}
        
        for agreement in self.browse(cr, uid, ids, context=context):
            available_levels = [approve.member_approve_level
                                    for approve in agreement.approve_member_ids] or [0]
            available_levels.sort()
            approved_levels = [approve.member_approve_level 
                                    for approve in agreement.approve_member_ids
                                    if approve.approved] or [min(available_levels)]
            approved_levels.sort()
            
            current_level = max(approved_levels)
            
            if available_levels.count(current_level):
                available_count = available_levels.count(current_level)
                available_count -= approved_levels.count(current_level) - 1
                while available_levels.count(current_level) != available_count:
                    available_levels.remove(current_level)
                if available_levels.index(current_level) < len(available_levels) - 1:
                    current_level = available_levels[available_levels.index(current_level) + 1]
            
            result[agreement.id] = current_level
        
        return result

    def _approved_level_search(self, cr, uid, obj, name, args, context=None):
        ids = self._approved_level(cr, uid, self.search(cr, uid, [], context=context), name, args, context=context)
        let, operator, value = args[0]
        if operator == '=': operator = '=='
        result = [agreement_id for agreement_id, approved_level in ids.iteritems()
                                if isinstance(operator, (str, unicode)) and operator in ['==', '!=', '<>'] and
                                    isinstance(value, (int, long)) and
                                    eval('approved_level %s value' % (operator))] or []
        return [('id', 'in', result)]

    def _approver2agr_get(self, cr, uid, ids, context=None):
        result = {}
        for approver in self.pool.get('df.approval.committee.agreement.approve').browse(cr, uid, ids, context=context):
            result[approver.agreement_id.id] = True
        return result.keys()
    
    def _dictamen(self, cr, uid, ids, field, arg, context=None):
        """return all comments, related to the actual document"""

        result = {}
        comments = ''
        agree_obj = self.pool.get('df.approval.committee.agreement')
        
        for agree in self.browse(cr, uid, ids, context):
            for approver in agree.approve_member_ids:
                if approver.commend:
                    comments += " %s\n" % string.ljust(approver.commend, 80)
            result[agree.id] = comments.encode('utf-8')

        return result

    _columns = {
        'approve_member_ids': fields.one2many('df.approval.committee.agreement.approve', 'agreement_id', _('Approvers')),
        'approved': fields.function(_all_parties_approved, fnct_search=_all_parties_approved_search, type='boolean', string='Approved', method=True),
        'approved_level': fields.function(_approved_level, fnct_search=_approved_level_search, type='integer', string='Approved Level', method=True,
            store={
                'df.approval.committee.agreement': (lambda s, c, u, i, ctx={}: i, ['approve_member_ids'], 10),
                'df.approval.committee.agreement.approve': (_approver2agr_get, ['member_approve_level', 'approved'], 10),
                }),
        'dictamen': fields.function(_dictamen, type='text', string='Dictamen', method=True, readonly=True),
        }

    _defaults = {
        # 'approve_member_ids': _get_default_approve_members,
    }

    def create(self, cr, uid, vals, context=None):
        agreement_id = super(df_approval_committee_agreement_related, self).create(cr, uid, vals, context=context)
        # copy all approvals of act.approval to agreement.approval
        data_obj = self.pool.get('df.approval.committee.act.approve')
        try:
            data_ids = data_obj.search(cr, uid, [('document_type', '=', vals['document_type']), ('act_id', '=', vals['act_id'])], context=context)
            if data_ids:
                items = data_obj.browse(cr, uid, data_ids, context=context)
                if context and 'no_store_function' in context:
                    del context['no_store_function']
                for item in items:
                    self.pool.get('df.approval.committee.agreement.approve').create(cr, uid, {
                        'document_type': item.document_type,
                        'member_id': item.member_id.id,
                        'member_approve_level': item.member_approve_level,
                        'agreement_id': agreement_id,
                        'approved': False
                    }, context)
#                self.write(cr, uid, [agreement_id], {
#                            'approved_level': self._approved_level(cr, 
#                                                                   uid, 
#                                                                   [agreement_id], 
#                                                                   'approved_level', 
#                                                                   {}, 
#                                                                   context=context)[agreement_id]
#                            }, context=context)
        except Exception, e:
            pass

        return agreement_id

df_approval_committee_agreement_related()

# class df_approval_committee_document_type_configuration(osv.osv):
#    _name = 'df.approval.committee.document.conf'
#
#    _columns {
#        'document_type': fields.selection(DOCUMENT_TYPES, 'Document Type'),
#        'pending_state': fields.char('Approval Pending State', 64, store=False),
#        'manager_member_ids': fields.many2many('hr.employee', 'df_approval_committee_document_conf_member_rel', 'document_conf_id', 'manager_id', string='Document Managers'),
#    }

#
# class df_approval_committee_document_sync(osv.osv):
#    """ Create the foreign keys record for the model in the install/update proccess to sync
#        with the already created records that exists prior to model installation.
#        """
#    def _auto_end(self, cr, context=None):
#        """ Create the foreign keys records for the givent model. """
#        super(df_approval_committee_document_sync, self)._auto_end(cr, context=context)
#        if self._inherits and "df.approval.committee.document" in self._inherits.keys():
#            model_obj = self.pool.get('df.approval.committee.document')
#            model_field = self._inherits["df.approval.committee.document"]
#
#            if self.search_count(cr, SUPERUSER_ID, [(model_field,'=',False)], context=context):
#                for id in self.search(cr, SUPERUSER_ID, [(model_field,'=',False)], context=context):
#                    document_id = model_obj.create(cr, SUPERUSER_ID, {
#                                                        'document_type': self._name,
#                                                        'pending_state': self._defaults.get('pending_state', '')
#                                                    }, context=context)
#                    self.write(cr, SUPERUSER_ID, id, {model_field: document_id}, context=context)
#                cr.commit()
#

