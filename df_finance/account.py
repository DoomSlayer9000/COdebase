# -*- encoding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (c) 2008 Zikzakmedia S.L. (http://zikzakmedia.com) All Rights Reserved.
#                       Jordi Esteve <jesteve@zikzakmedia.com>
#    Copyright (c) 2008 Acysos SL. All Rights Reserved.
#    $Id$
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU General Public License as published by
#    the Free Software Foundation, either version 3 of the License, or
#    (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU General Public License for more details.
#
#    You should have received a copy of the GNU General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################

from osv import fields, osv

class account_move(osv.osv):
	"""
	This class is redefine for use the function revert move.
	Is inherit of the account.move class
	"""
	_name = 'account.move'
	_inherit = 'account.move'
	
	def revert_move(self, cr, uid, ids, journal, period, date, reconcile=True,
																context={}):
		"""
        This function revert_move: Function that revert a move.
        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: list of id,
        @param journal: journal,
        @param period: period,
        @param date: date,
        @param reconcile: reconcile is true if you want reconcile the move,
        @param context: context arguments, like lang, time zone
        @return: Returns the move id revert.
        """
		#Revierte un asiento contable
		
		#Recorre los asientos que se pasan como parámetro 
		for move in self.browse(cr, uid, ids):
			
			#Si no se pasa el diario como  parámetro 
			if not journal:
				#Se toma el del asiento
				journal = move.journal_id.id
			
			#Si no se pasa el período como parámetro
			if not period:
				#Se tooma el del asiento
				period = move.period_id.id
			
			#Se guarda el estado del asiento original
			original_state = move.state
			
			context['write'] = move.journal_id.type
			#Se le pone estado borrador
			self.write(cr, uid, [move.id], {'state':'draft'}, context)
			#Se hace una copia del asiento
			copy_id = self.copy(cr, uid, move.id)
			
			name = move.name
			#Si el asiento original no tiene un nombre definido
			if not name:
				#Obtengo el diario
				journal_obj = self.pool.get('account.journal').browse(cr, uid,
																	journal)
				#Si tiene una secuencia asociada
				if journal_obj.sequence_id:
					#Obtengo el número de secuencia que le toca
					name = self.pool.get('ir.sequence').get(cr, uid, 
												  journal_obj.sequence_id.code)
			
			#Le defino el diario, período, nombre y fecha del asiento
			self.write(cr, uid, [copy_id], {'journal_id': journal,
											'period_id': period, 'name':name,
											'date': date}, context)
			#Obtengo el asiento revertido
			copy_move = self.browse(cr, uid, copy_id)
			
			#Recorro las líneas
			for line in copy_move.line_id:
				#pongo lo que estaba en el débito en el crédito y lo que estaba
				#en el crédito en el débito
				line.write({'credit': line.debit, 'debit': line.credit},
						context)
			
			#Si el estado del asiento original es diferente de borrador
			if original_state <> 'draft':
				#Lo posteo
				self.post(cr,uid, [move.id, copy_move.id])
			
			if reconcile:
				reconcile_lines = self.pool.get('account.move.line').\
						search(cr, uid, [('account_id.reconcile','=','True'),
										('move_id','in',[move.id, copy_id])])
				self.pool.get('account.move.reconcile').create(cr, uid,
					{'type': 'manual',
					'line_id': map(lambda x: (4,x,False), reconcile_lines),
					'line_partial_ids': map(lambda x: (3,x,False),
										reconcile_lines)})
		return copy_id

account_move()
