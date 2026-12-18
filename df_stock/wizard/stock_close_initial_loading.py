# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2004-2010 Tiny SPRL (<http://tiny.be>).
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

from osv import osv, fields
from tools.translate import _
import decimal_precision as dp
import time

class df_stock_close_initial_loading(osv.osv_memory):
	_name = 'df.stock.close.initial.loading'
	_description = 'Close Stock Initial Loading'


	_columns = {
	   'company_id':fields.many2one('res.company',
									   'Company',
									   required=True),
	   'finish_initial_loading': fields.boolean('Finish Initial Loading')
	}
	_defaults = {
		'company_id': lambda self, cr, uid, c: self.pool.get('res.company').\
						_company_default_get(cr,uid,'res.users',context=c)
	}

	def onchange_company_id(self,cr,uid,ids,company_id):
		res = {'value':{'company_id':company_id,
						'finish_initial_loading':False
						}}

		if company_id:
			company=self.pool.get('res.company').browse(cr,uid,company_id)

			res = {'value':{
						'company_id':company_id,
						'finish_initial_loading':not company.stock_opening_done
						}}

		return res

	def round(self,number,digits=0):
		x=pow(10,digits)
		return round(number*x)/x

	def next(self, cr, uid, ids, context=None):
		if context is None:
			context = {}
		wizard=self.browse(cr,uid,ids[0])

		company=wizard.company_id
		#buscar que no existan movimientos pendientes para la compañía
		picking_obj=self.pool.get('stock.picking')
		picking_ids=picking_obj.search(cr,uid,[('company_id','=',company.id),('state','not in',['done','cancel'])])
		pickings=picking_obj.browse(cr,uid,picking_ids)

		if pickings:
			raise osv.except_osv(_("Error!"),_("Can not close initial load period for this company because there are pending stock moves. Cancel, confirm or remove all stock moves of this company in order to close initial load period."))

		product_obj=self.pool.get('product.product')
		product_ids=product_obj.search(cr,uid,[('type','=','product')])
		products=product_obj.browse(cr,uid,product_ids)
		context.update({
	            'states': ['done'],
	            'what': ['in','out']
	        })
		
		if wizard.finish_initial_loading:
			#----------------------------------------------
			# comprobar el cuadre de las cuentas de
			# inventario con la contabilidad
			#----------------------------------------------
##			account_balance={}
##			line_ids=[]
##					
##			for product in products:
##				if product.company_id is None or product.company_id.id==company.id:
##					accounts = product_obj.get_product_accounts(cr,uid,product.id,context)
##					stock_account_id=accounts['property_stock_valuation_account_id']
##					
##					availability=product_obj.get_product_available(cr, uid, [product.id], context=context)
##					product_qty_available=availability[product.id]
##					
##					product_standard_price=product.price_get('standard_price', context=context)[product.id]
##			
##					balance=product_qty_available*product_standard_price
##
##					if not stock_account_id and balance:
##						raise osv.except_osv(_("Error!"),_("Product '%s' has no stock valuation account. Define an stock valuation account for its category.") %product.name)
##
##					prec=dp.get_precision('Account')(cr)[1]
##
##
##					#para saldo y precio inicial al comenzar el almacen
##					product_obj.write(cr,uid,[product.id],
##								{
##									'initial_qty':product_qty_available,
##									'initial_price': product_standard_price,
##								})
##
##					if stock_account_id:
##						if account_balance.has_key(stock_account_id):
##							account_balance[stock_account_id]+=self.round(balance,prec)
##						else:
##							account_balance[stock_account_id]=self.round(balance,prec)
##
##			for k,v in account_balance.items():
##				#saldo de k
##				account=self.pool.get('account.account').browse(cr,uid,k)
##				if v != account.balance:
##					line_ids.append({'account_id':account.id,'stock_balance':v,'account_balance':account.balance})
##			if line_ids:
##				data_obj = self.pool.get('ir.model.data')
##				id2 = data_obj._get_id(cr, uid, 'df_stock', 'df_stock_balance_differences_form_view')
##				if id2:
##					id2 = data_obj.browse(cr, uid, id2, context=context).res_id
##
##				return {
##						'view_type': 'form',
##						'view_mode': 'form',
##						'res_model': 'df.stock.balance.differences',
##						'views': [(id2, 'form'), (False, 'tree'), (False, 'calendar'), (False, 'graph')],
##						'type': 'ir.actions.act_window',
##						'target': 'new',
##						'context': {'line_ids': line_ids}
##				   }
##
			data_obj = self.pool.get('ir.model.data')
			id2 = data_obj._get_id(cr, uid, 'df_stock', 'df_stock_close_initial_loading_confirm_form_view')
			if id2:
				id2 = data_obj.browse(cr, uid, id2, context=context).res_id

			return {
						'view_type': 'form',
						'view_mode': 'form',
						'res_model': 'df.stock.close.initial.loading.confirm',
						'views': [(id2, 'form'), (False, 'tree'), (False, 'calendar'), (False, 'graph')],
						'type': 'ir.actions.act_window',
						'target': 'new',
						'context': {'company_id': company.id,'close_ok':True}
				   }

		return {'type': 'ir.actions.act_window_close'}


df_stock_close_initial_loading()

class df_stock_balance_differences_line(osv.osv_memory):
	_name = 'df.stock.balance.differences.line'
	_description = 'Line of Stock Balance Differences'

	def round(self,number,digits=0):
		x=pow(10,digits)
		return round(number*x)/x

	def _difference_calc(self,cr, uid, ids, name, arg, context):
		lines=self.browse(cr,uid,ids)
		res={}
		precision=dp.get_precision('Account')(cr)[1]

		for line in lines:
			res[line.id]=self.round(line.account_balance-line.stock_balance,precision)

		return res

	_columns = {
	   'wizard_id':fields.many2one('df.stock.balance.differences', 'Wizard', required=False),
	   'account_id': fields.many2one('account.account', 'Account', required=True),
	   'stock_balance': fields.float('Stock balance',digits_compute=dp.get_precision('Account')),
	   'account_balance': fields.float('Account balance',digits_compute=dp.get_precision('Account')),
	   'difference': fields.function(_difference_calc,
						 type='float',
						 string="Difference",
						 method=True,
						 store=False,
						 multi=False,
						 arg=None,
						 fnct_inv=None,
						 fnct_inv_arg=None,
						 fnct_search=None,
						 obj=None),
	}
df_stock_balance_differences_line()

class df_stock_balance_differences(osv.osv_memory):
	_name = 'df.stock.balance.differences'
	_description = 'Find Stock balance Differences'

	def _get_lines(self, cr, uid, context=None):

		line_obj = self.pool.get('df.stock.balance.differences.line')

		ctx_key = 'line_ids' if context.get('line_ids') is not None else 'active_ids'
		ids=[]
		for line in context.get(ctx_key,[]):
			ids.append(line_obj.create(cr,uid,line,context))


		return ids

	_columns = {
	   'company_id':fields.many2one('res.company',
									   'Company',
									   required=True),
	   'line_ids': fields.one2many('df.stock.balance.differences.line','wizard_id','Lines'),
	}
	_defaults = {
		'company_id': lambda self, cr, uid, c: self.pool.get('res.company').\
						_company_default_get(cr,uid,'res.users',context=c),
		'line_ids':_get_lines
	}

	def round(self,number,digits=0):
		x=pow(10,digits)
		return round(number*x)/x

	def confirm(self, cr, uid, ids, context=None):
		if context is None:
			context = {}
		wizard=self.browse(cr,uid,ids[0])
		if wizard.insurance:
			company=wizard.company_id

			product_obj=self.pool.get('product.product')
			product_ids=product_obj.search(cr,uid,[('type','=','product')])
			products=product_obj.browse(cr,uid,product_ids)



			return {'type': 'ir.actions.act_window_close'}

df_stock_balance_differences()

class df_stock_close_initial_loading_confirm(osv.osv_memory):
	_name = 'df.stock.close.initial.loading.confirm'
	_description = 'Close Stock Initial Loading Confirm'

	_columns = {
	   'company_id':fields.many2one('res.company',
									   'Company',
									   required=True),
	   'close_ok': fields.boolean('Can Close?'),
	   'insurance': fields.boolean('Confirmation'),
	}

	def _get_default_company(self, cr, uid, context=None):
		return context.get('company_id',False)

	def _get_default_close_ok(self, cr, uid, context=None):
		return context.get('close_ok',False)

	_defaults = {
		'company_id': _get_default_company,
		'close_ok': _get_default_close_ok,
		'insurance': False,
	}

	def confirm(self, cr, uid, ids, context=None):
		if context is None:
			context = {}

		wizard=self.browse(cr,uid,ids[0])
		if wizard.insurance:
			company=wizard.company_id

			product_obj=self.pool.get('product.product')
			product_ids=product_obj.search(cr,uid,[('type','=','product')])
			products=product_obj.browse(cr,uid,product_ids)

			for product in products:
				date = '1970-01-01'
				found=False
				move_ids = self.pool.get('stock.move').search(cr, uid, [('product_id', '=', product.id)])
				moves = self.pool.get('stock.move').browse(cr, uid, move_ids)
				for move in moves:
					if move.picking_id.date > date:
						date = move.picking_id.date
						found=True


				if found == False:
					date = time.strftime('%Y-%m-%d %H:%M:%S')
					found = True
				#para saldo y precio inicial al comenzar el almacen
				product_obj.write(cr,uid,[product.id],
							{
								'initial_qty':product.qty_available,
								'initial_price': product.standard_price,
								'initial_date': (False,date)[found],
							})

			self.pool.get('res.company').write(cr,uid,[company.id],
							{
								'stock_opening_done':True,
								'stock_opening_date': date,
							})

		return {'type': 'ir.actions.act_window_close'}

df_stock_close_initial_loading_confirm()
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
