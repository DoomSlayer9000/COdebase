# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (c) 2008-2010 Zikzakmedia S.L. (http://zikzakmedia.com) All Rights Reserved.
#                            Jordi Esteve <jesteve@zikzakmedia.com>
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

{
    "name" : "Certification of SUITE installer",
    "version" : "1.0",
    "author" : "Cuban Localization Team",
    'website' : '',
    "category" : "Profile",
    "description": 	"""
							This module is created from a decision taken 
							at the workshop held in October 2013
					""",
    "license" : "GPL-3",
    "depends" : [
				'df_hr_base',
				'df_account',
    
				# (df_account, df_asset)
				'df_asset_stock_integration',		# (df_base, df_base_web, df_hr_base, df_indicator)
													# (df_invoice, df_invoice_stock, df_period_fixed_bug)
													# (df_stock)
			#	'df_asset_close_period',
			#	'df_asset_planning_integration',
				
				# (df_audittrail)
				'df_base_audittrail', 				# (df_invoice_audittrail)
				'df_asset_inventory',
				'df_asset_reports',
                'df_asset_invoice',
		# Todo OK
					
				# Presupuesto (df_budget_planning, df_budget_planning_area) [51]
					#'df_budget_planning_account', 	---> Hay que quitarle la dependencia a dual_currency
					'df_budget_planning_contract', 		# (df_contract, df_crm, df_contract_audittrail, df_contract_crm)
					'df_budget_planning_finance',		# (df_finance, df_contract_purchases, df_contract_finance)
					'df_budget_planning_invoice',
					#'df_budget_planning_multi_company',		# (multi_company)
					'df_budget_planning_payroll',		# (df_payroll, df_payroll_account, df_hr_prepayroll, df_payroll_config, df_hr_timesheet)
														# (df_hr_evaluation, df_hr, df_report_base, df_hr_holidays, df_hr_holidays_timesheet)
					'df_budget_planning_purchase',		# (df_procurement, df_purchase_stock)
					'df_budget_planning_sales',			# (df_sale, df_sale_stock, df_sale_contract, df_sale_crm)
				# Almacén
				
				# Producción ()	[56]
					#'df_production',
					#'df_production_substitute',			# ()
					#'df_production_cost',				# (df_production_assets)	+ df_work_order + df_work_order_procurement
					#'df_production_stock',
					#'df_production_meter_reading'	---> Este no se presentó en Producción	
				# Comercial	() [70]
					#'df_voucher',	(df_sale_voucher) ---> Este se instala cuando no está finanzas
					#'df_sales_charge'		--> Este igual
					#'df_contract_approval', 			# (df_approval_committee, df_purchase_approval)
#					'df_contract_analytic_plans',		#
					'df_invoice_treasury_purchase',		# (df_invoice_treasury, df_treasury)
					'df_payment_order_invoice',			# (df_payment_order_document_base, df_payment_order, df_payment_order_approval_committe)
														# (df_payment_order_purchase, df_payment_order_sale, df_payment_order_treasury)
				# Proyecto ()
					#'df_project',						# (df_change_base)
					#'df_project_time_schedule',
					#'df_document_administrative',		# (df_document, df_dynamic_model)
				# Mantenimiento ()
					#'df_maintenance_unexpected',		# (df_maintenance)
					#'df_maintenance_plan',				# (df_maintenance_preventive, df_meter_reading) + df_maintenance_procurement
				# Incidencia ()
					#'df_issue_change',					# (df_issue_problem, df_issue_support, df_issue_base, df_issue, df_issue_configuration)
														# (df_issue_service_order_base, df_support_contract)
				#	'df_issue_contract_config',			# (df_issue_support_contract, df_issue_base_procurement, df_issue_support_procurement, df_issue_problema_procurement)
				# Finanzas ()
					'df_bank',
					'df_cash',
					'df_distribution',
                    #'countervalue',
					#'df_magnetic_card',
				#	'df_finance_reconcile',
					'df_cash_flow',
					#'df_treasury_approval',
					'df_payment_order',
					
				# Portadores
					#'df_energy_base',
					#'df_energy_magnetic_card',
					#'df_energy_electricity',
					#'df_energy_stock',
					#'df_fleet',
					#'df_energy_planning',
					
				# Capital Humano
					#'df_hr_selection',					# (df_hr_recruitment)
					#'df_hr_job_training',
					#'df_hr_subsidy',
					
				# Nómina
					'df_payroll',						# (df_hr_evaluation)
					'df_payroll_config',				# (df_hr_prepayroll, df_hr_timesheet, df_hr_holidays)
					'df_payment_order_payroll',
					'df_payroll_cash',
					
				# Control Interno
					#'df_internal_control_risk_assessment',	# (df_internal_control_process_management, df_internal_control_base)
					#'df_internal_control_subp_evaluation',
				
				# Reporteador
					#'df_report_admin',
					#'df_report',
					
				# Documental
					#'df_document_distribution',
					#'df_document_xappian',
					
				# BI
					#'df_bi_dashboard_designer',			# (df_bi_viewer, df_bi_cube_designer, df_bi_etl_tool, df_bi_commons, df_bi)
				
				# Otros
				#	'df_indicator_countervalue',
				#	'df_payment_order_advanced',
					
				
				],
    "init_xml" : [],
    "demo_xml" : [],
    "update_xml" : [
    ],
    "auto_install": False,
    "installable": True
}

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
