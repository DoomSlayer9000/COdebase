# -*- coding: utf-8 -*-
##############################################################################
#
#    Desoft OpenERP, Open Source Management Solution for Cuban Enterprise
#    Copyright (C) 2013- Desoft Hlg
#
#    This file is part of the df_hr_recruitment module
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
"""
 @author: Desoft Hlg
"""
from osv import fields,osv
from tools.translate import _
import time
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta
from dateutil import parser
import re
from df_hr_base.df_hr_utils import _check_unique

#===============================================================================
#     Selección/Técnicas de selección
#===============================================================================
class df_hr_selection_technique(osv.osv):
    """ Class that manages selection techniques """
    _name = 'df.hr.selection.technique'
    _description = 'Selection techniques'
    _columns = {
                'name':fields.char('Name', size=64, required=True, readonly=False),
                'mode':fields.selection([
                    ('individual','Individual'),
                    ('collective','Collective'),
                    ],    'Mode', select=True, readonly=False),

                'clasification':fields.selection([
                        ('knowledge', 'Knowledge technique'),
                        ('personality', 'Personality technique'),
                        ('proficiency', 'Proficiency technique'),
                        ('intelligence', 'Intelligence technique'),
                         ], 'Classification', select=True, readonly=False),
                'note': fields.text('Description'),
        }
    
    _constraints = [
        (_check_unique, 'The name must be unique!', ['name'])
    ]    
    
    _sql_constraints = [
        ('df_hr_selection_technique_name_unique', 'unique(name)', 'The name must be unique!'),
    ]
df_hr_selection_technique()

#===============================================================================
# Seleccion candidato
#===============================================================================
class hr_applicant(osv.osv):
    """ Adds som fields to original class and override som functions"""
    _inherit = 'hr.applicant'
    # Do not touch _name it must be same as _inherit
    #_name = 'hr.applicant'
    def _get_results_from_result(self,cr, uid, ids, context=None):
        """
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: List of results’s IDs
        @return: calculated result for this test, this function can be redefined in subclasses
        @param context: A standard dictionary for contextual values
        """
        res={}
        result_ids = self.pool.get("df.hr.selection.result").browse(cr, uid, ids, context=context)
        for r in result_ids:
            res[r.name.id] = True
        return res.keys()


    def _get_score(self,cr, uid, ids,fields, args, context=None):
        """
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: List of results’s IDs
        @return: calculated result for this test, this function can be redefined in subclasses
        @param context: A standard dictionary for contextual values
        """
        res={}
        for app in self.browse(cr, uid, ids, context=context):
            suma = sum([result.result for result in app.results_ids])
        res[app.id] = suma
        return res

    def name_get(self, cr, uid, ids, context=None):
        """ Overrides name_get to modify applicant name"""
        if context is None:
            context = {}
        if not ids:
            return []
        res = []
        for obj in self.browse(cr, uid, ids, context=context):
            res.append((obj.id, obj.partner_name+ ' ' +obj.last_name or False))
        return res


    _columns = {
                'process_id':fields.many2one('df.hr.selection.process', 'Selection Process', required=False),
                'results_ids':fields.one2many('df.hr.selection.result', 'name', 'Result test', required=False),
                'score': fields.function(_get_score, method=True, type='float', string='Score',help="Earned score on the selection process."
                                         ,store={'df.hr.selection.result':(_get_results_from_result,['result','eval'],10)}),

                }


hr_applicant()

#===============================================================================
#     Selección/Proceso de selección
#===============================================================================
class df_hr_selection_process(osv.osv):
    """ This class manages selection processes"""
    _name = 'df.hr.selection.process'
    _description = 'Selection process'
    _inherit = 'mail.thread'

    def _get_candidate_qty(self, cr, uid, ids, fields, args, context=None):
        """ Returns the quantity of candidates per selection process
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: List of results’s IDs
        @return: calculated result for this test, this function can be redefined in subclasses
        @param context: A standard dictionary for contextual values
        """
        res={}
        for result in self.browse(cr, uid, ids, context=context):
            res[result.id]=len(result.candidate_ids)
        return res

    def _get_state_from_tests(self,cr, uid, ids, context=None):
        """
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: List of results’s IDs
        @return: calculated result for this test, this function can be redefined in subclasses
        @param context: A standard dictionary for contextual values
        """
        res={}
        test_ids=self.pool.get("df.hr.selection.test").browse(cr, uid, ids, context=context)
        for r in test_ids:
            res[r.technique_id.id] = True
        return res.keys()

    def _get_progress(self, cr, uid, ids, fields=False, args=False, context=None):
        """ Computes progress of selection process
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: List of results’s IDs
        @return: calculated result for this test, this function can be redefined in subclasses
        @param context: A standard dictionary for contextual values
        """
        res={}
        for process in self.browse(cr, uid, ids, context=context):
            cant_test=len(process.test_ids)
            if cant_test:
                cant_test_done_ids=self.pool.get('df.hr.selection.test').search(cr, uid, [('state','=','done')], context=context)
                cant_test_done=len(cant_test_done_ids)
                progress=(cant_test_done * 100)/cant_test
                res[process.id]=progress
            else:
                res[process.id]=0
        return res

    _columns = {

                'name':fields.char('Name', size=64, required=True, readonly=False),
                'message_ids': fields.one2many('mail.message', 'res_id', 'Messages', domain=[('model','=',_name)]),
                'state':fields.selection([
                        ('draft', 'New'),
                        ('progress', 'In progress'),
                        ('cancel', 'Cancel'),
                        ('completed', 'Completed'),
                         ], 'State', select=True, readonly=False),
                #TODO : import time required to get currect datetime
                'start_date': fields.date('Start date'),
                #TODO : import time required to get currect datetime
                'end_date': fields.date('End date'),
                'candidate_ids':fields.one2many('hr.applicant', 'process_id', 'Candidates', required=False),
                'call_id':fields.many2one('df.hr.recruitment.call', 'Call'),
                'job_id': fields.many2one('hr.job', 'Job', required=True, ondelete='cascade'),
                'test_ids':fields.one2many('df.hr.selection.test', 'process_id', 'Schedule', ondelete='cascade', required=False),
                'progress': fields.function(_get_progress, method=True, type='float', string='Progress'
                                            ,store={'df.hr.selection.test':(_get_state_from_tests,['state'],10)}),
                'candidate_qty': fields.function(_get_candidate_qty, method=True, type='integer', string='Candidates Quantity', store=True),


                }

    _defaults = {
                 'state':'draft',
                 'start_date':lambda * a: time.strftime('%Y-%m-%d'),
                   }

    def onchange_call(self, cr, uid, ids, call, context=None):
        """ Updates job_id field in the view when call field is changed """
        result = {}
        if call:
            result['job_id'] = self.pool.get('df.hr.recruitment.call').browse(cr, uid, call, context=context).job_id.id
            return {'value': result}
        return {'value': {'job_id': False}}

    def add_candidate_by_call(self, cr, uid, ids, context=None):
        """ Updates candidate_ids field in the view """
        if ids:
            process_id=ids[0]
            candt_id=self.browse(cr, uid, process_id, context=context).candidate_ids
            job_id=self.browse(cr, uid, process_id, context=context).job_id.id
            if len(candt_id):
#                raise osv.except_osv(_('Error!'), _("The process have candidates already!!!"))
                 raise osv.except_osv(_('Error!'), _("El proceso ya tiene al menos un candidato!!!"))

            applicant_ids=self.pool.get('hr.applicant').search(cr, uid, [('job_id','=',job_id),('state','=','open'),('process_id','=',False)], context=context)
            applicant_pool=self.pool.get('hr.applicant')
            applicant_pool.write(cr, uid, applicant_ids, {'process_id': process_id,}, context=None)
            return {
                    'value': {'candidate_ids':applicant_ids}
                    }
        return {
                'value': {'candidate_ids':False}
                }


    def onchange_schedule(self, cr, uid, ids, test_ids, end_date,context=None):
        """ Updates some fields related to date and sets state to 'progress' if necessary """
        res={}
        last_test = test_ids[len(test_ids)-1]
        if last_test[1]==False:
            res=last_test[2]
            self.write(cr, uid, ids, {'state': 'progress', }, context=context)
            if res['start_date'] > end_date:
                return {
                    'value': {'end_date':res['start_date'], }
                    }

    def process_completed(self,cr, uid, ids, context=None):
        """ Finishes the selection process """
        applicant_pool=self.pool.get('hr.applicant')
        pending_applicant_ids=applicant_pool.search(cr, uid, [('state','=','open'),('process_id','=',ids[0])], context=context)
        applicant_pool.write(cr, uid, pending_applicant_ids, {'state': 'pending', })
        self.write(cr, uid, ids, {'state': 'completed', }, context=context)
        return True

    def process_cancel(self,cr, uid, ids, context=None):
        """ Cancels the process"""
        self.write(cr, uid, ids, {'state': 'cancel', }, context=context)
        return True

    def unlink(self, cr, uid, ids, context=None):
        """ Override method unlink to fix translation errors"""
        for process in self.browse(cr, uid, ids, context=context):
            if process.state <> 'draft':
                if context['lang']=='es_ES':
                    raise osv.except_osv(_('Error!'),'Solo los procesos Nuevos o Cancelados pueden eliminarse.')
                else:
                    raise osv.except_osv(_('Error!'),'Only New or Closed processes can be deleted.')
        return super(df_hr_selection_process, self).unlink(cr, uid, ids, context)

    def _check_fecha(self, cr, uid, ids,context=None):
        """ Checks process start and end date """
        for process in self.read(cr, uid, ids, ['start_date', 'end_date']):
            if process['start_date']:
                if process['start_date'] < time.strftime('%Y-%m-%d'):
                    return False

            if process['end_date']:
                if process['start_date'] > process['end_date']:
                    return False
        return True

    def _check_fecha_call(self, cr, uid, ids,context=None):
        """ Checks applicant call start and end date """
        for process in self.browse(cr, uid, ids):
            if process.call_id and process.call_id.end_date and process.start_date < process.call_id.end_date:
                return False
        return True

    def _check_job_id(self, cr, uid, ids,context=None):
        """ Selection process job must be equal to candidate job"""
        for process in self.browse(cr, uid, ids):
            for candidate in process.candidate_ids:
                if process.job_id.id <> candidate.job_id.id:
                    return False
        return True

    _constraints = [(_check_fecha, _('Error! The start-date must be lower than the process end-date.'), ['end_date']),
                    (_check_fecha_call, _('Error! The start-date must be higher than the call end-date.'), ['start_date']),
                    (_check_job_id, _('Error! One or more candidates do not have the specified job.'), ['candidate_ids'])
                   ]

df_hr_selection_process()

#===============================================================================
#     Selección/Cronograma del proceso de selección
#===============================================================================
class df_hr_selection_test(osv.osv):
    """ Manages selection tests schedule """
    _name = 'df.hr.selection.test'
    _description = 'Schedule Selection Test'
    _order = 'process_id,start_date desc'
    _rec_name = 'technique_id'

    def _get_attendant_user_list(self,cr, uid, ids, field_name, args, context):
        """
        return: users's list to belong of HR Attendant group
        """
        lst=[]
        group_pool=self.pool.get('res.groups')
        group_id=group_pool.search(cr, uid,[('name','=','HR Attendant')])
        for group in group_pool.browse(cr, uid,group_id):
            for user in group.users:
                lst.append(user.id)

        value = str(lst) if lst else '[]'
        if ids:
            return dict((id, value) for id in ids)
        return value



    _columns = {
        'technique_id':fields.many2one('df.hr.selection.technique', 'Selection technique', required=True, ondelete='cascade'),
        'start_date': fields.datetime('Start date'),
        'place':fields.char('Place', size=64, required=False, readonly=False),
        'user_id':fields.many2one('res.users', 'Attendant', required=True),
        'process_id':fields.many2one('df.hr.selection.process','Selection process', ondelete='cascade', required=True),
        'weight': fields.float('Weight', digits=(2,2)),
        'result_ids':fields.one2many('df.hr.selection.result', 'test_id', 'Results', required=False),
#       'best_result': fields.float('best_result', digits=(2,2)),
        'note_id': fields.related('technique_id','note', type='text', relation='df.hr.selection.technique', string='Description'),
        'state':fields.selection([
            ('draft','Draft'),
            ('done','Done'),
            ],    'State', select=True, readonly=True),

        'attendant_user_list': fields.function(_get_attendant_user_list, type='char',string='attendant user list', method=True),

        }
    _defaults = {
        'start_date': lambda * a: time.strftime('%Y-%m-%d %H:%M:%S'),
        'weight':1.0,
        'state':'draft',
        'attendant_user_list':lambda self, cr, uid, context: self._get_attendant_user_list(cr, uid, None, None, None, context),
        }

    def name_get(self, cr, uid, ids, context=None):
        """ Gets the name depending on the technique """
        if context is None:
            context = {}
        if not ids:
            return []
        res = []
        for obj in self.browse(cr, uid, ids, context=context):
            res.append((obj.id, obj.technique_id.name))
        return res

    def add_candidate(self, cr, uid, ids, context=None):
        """ Adds candidates results to 'df.hr.selection.result' model and
        updates result_ids field in the view
        """
        if ids:
            # Eliminar si existen resultados previos
            results_pool=self.pool.get('df.hr.selection.result')
            prev_result_ids=results_pool.search(cr, uid, [('test_id','=',ids[0])], context=context)
            results_pool.unlink(cr,uid,prev_result_ids, context=context)
            #Crear nuevos resultados segun candidatos en el proceso de seleccion
            process_id=self.browse(cr, uid, ids[0], context=context).process_id.id
            process_pool=self.pool.get('df.hr.selection.process')

            candidate_results_ids=[]
            for cand in process_pool.browse(cr,uid,process_id,context=context).candidate_ids:
                candidate_results_ids=results_pool.create(cr, uid, {'test_id': ids[0],'name':cand.id,'eval':0}, context=context)

            return {
                'value': {'result_ids':candidate_results_ids}
                }
        return {
                'value': {'result_ids':False}
                }

    def case_done(self, cr, uid, ids,context=None):
        """ Sets selection test's state to 'done' """
        self.write(cr, uid, ids, {'state': 'done', }, context=context)
        return True

    def _check_dates(self, cr, uid, ids, context=None):
        " Checks dates range "
        for test in self.browse(cr, uid, ids):
            if test.process_id.end_date:
                start_date=datetime.strptime(test.process_id.start_date,"%Y-%m-%d").date()
                end_date=datetime.strptime(test.process_id.end_date,"%Y-%m-%d").date()
                date=datetime.strptime(test.start_date[:10],"%Y-%m-%d").date()
                if start_date > date or end_date < date:
                    return False
        return True

    def _check_aviability(self, cr, uid, ids,context=None):
        """ Technique and responsible cannot be repeated at same times """
        for test in self.browse(cr, uid, ids):
            process=test.process_id.id
            attendant=test.user_id.id

            #validar que la tecnica, el responsable no se repitan en la misma hora
            date=parser.parse(test.start_date)
            lapso = relativedelta(hours = 1)
            date_end=(date + lapso).strftime('%Y-%m-%d %H:%M:%S')

#            ('process_id','=',process),('start_date','>',test.start_date),('start_date','<',date_end),
            test_ids = self.search(cr, uid, [('user_id','=',attendant),  ('id','!=',test.id)])
            for t in self.browse(cr,uid,test_ids):
                if t.start_date >test.start_date and t.start_date <date_end:
#            if len(ids)>0:
                    return False
        return True


    _constraints = [(_check_dates, _('Error! Invalid dates range. Check the test start date are in the selection process dates range.'), ['end_date']),
                    (_check_aviability, _("Error! Overlap attendant's time"), ['end_date']),]

df_hr_selection_test()


#===============================================================================
#     Selección/Prueba aplicada
#===============================================================================

class df_hr_selection_result(osv.osv):
    '''
    Test results by candidate.
    '''
    _name = 'df.hr.selection.result'
    _description = 'Applied Selection Test'

    def _get_result(self, cr, uid, ids,fields, args, context=None):
        """ Returns the result of process
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: List of results’s IDs
        @return: calculated result for this test, this function can be redefined in subclasses
        @param context: A standard dictionary for contextual values
        """
        res={}
        for result in self.browse(cr, uid, ids, context=context):
            res[result.id]=result.test_id.weight * result.eval
        return res

    _columns = {

        'test_id':fields.many2one('df.hr.selection.test', 'Selection Test', ondelete='cascade',required=True),
        'name':fields.many2one('hr.applicant', 'Applicant', ondelete='cascade',required=True),
        'eval': fields.integer('Qualification',),
        'result': fields.function(_get_result, method=True, type='float', string='Result', store=True),
        'process_id': fields.related('test_id','process_id', type='many2one', relation='df.hr.selection.process', string='Process', store=True),

    }
df_hr_selection_result()

