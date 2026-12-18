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
from tools.translate import _

DOCUMENT_GROUP = {
                  'bank': [
                           'surcharge',
                           'banking_commission',
                           'adjustment',
                           'automated_payments',
                           'automated_charges'
                   ],
                  'cash': [
                           'cash_income_receipt',
                           'check_income_receipt',
                           'advanced_traveler_payment',
                           'petty_payment_voucher',
                           'check_deposit',
                           'cash_deposit',
                           'advanced_petty_payment',
                           'reimbursement'
                   ],
                  'treasury': [
                               'check',
                               'transfer',
                               'change_letter',
                               'be_payment',
                               'onat_model',
                               'liquidity_letter',
                               'credit_letter'
                   ]
}

DOCUMENT_TYPES = [
                  #Treasury Documents
                  ('check', _('Check')),
                  ('transfer', _('Transfer')),
                  ('change_letter', _('Change letter')),
                  ('be_payment', _('Be payment')),
                  ('onat_model', _('ONAT Model')),
                  ('liquidity_letter', _('Liquidity letter')),
                  ('credit_letter', _('Credit letter')),
                  #Bank Documents
                  ('surcharge', _('Surcharge')),
                  ('banking_commission', _('banking Commission')),
                  ('adjustment', _('Adjustment')),
                  ('automated_payments', _('Automated Payments')),
                  ('automated_charges', _('Automated Charges')),
                  #Cash Documents
                  ('cash_income_receipt', _('Cash Income Receipt')),
                  ('check_income_receipt', _('Check Income Receipt')),
                  ('advanced_traveler_payment',
                                            _('Advanced Traveler Payment')),
                  ('advanced_petty_payment', _('Advanced Petty Payment')),
                  ('petty_payment_voucher', _('Petty Payment Voucher')),
                  ('check_deposit', _('Check Deposit')),
                  ('cash_deposit', _('Cash Deposit')),
                  ('reimbursement', _('Reimbursement')),
]

DOCUMENT_NATURE = [
                  ('credit', _('Credit')),
                  ('debit', _('Debit')),
]

BUTTON_INVISIBLE_GROUP = {
                 'group1': ['check',
                                'transfer',
                                'onat_model',
                                'liquidity_letter',
                          ],
                 'group2': ['change_letter',
                                 'be_payment',
                          ],
                 'group3': ['transfer',
                                 'liquidity_letter',
                          ],
                 }

STATE_TRANSITION_GROUP = {
                 'group1': ['check',
                            'transfer',
                            'onat_model',
                            'liquidity_letter',
                          ],
                 'group2': ['change_letter',
                            'be_payment',
                            'credit_letter',
                          ],
                 }

DOCUMENT_WITH_TERMS = [
                  'change_letter',
                  'be_payment',
                  'credit_letter'
]


DOCUMENT_STATUS = [
                   ('draft', _('Draft')),
                   ('reviewed', _('Reviewed')),
                   ('pend_signature', _('Pending of Signature')),
                   ('pend_depos', _('Pending to Deposit')),
                   ('transit', _('Transit')),
                   ('returned', _('Returned')),
                   ('processed', _('Processed')),
                   ('annulled', _('Annulled')),
                   ('expired', _('Expired')),
                   ('cancelled', _('Cancelled')),
                   ('confirmed', _('Confirmed')),
                   ('pending', _('Pending')),
                   ('deposited', _('Deposited')),
                   ('bank_statement', _('From Bank')),
                   ('bank_statement_r', _('From Bank')),
                   ('pend_reimbursement', _('Pending to Reimbursement')),
                   ('pend_confirm', _('Pending to Confirm')),
                   ('pend_deposit', _('Pending to Deposit')),
                   ('pend_liquidate', _('Pending to Liquidate')),
                   ('reimbursement', _('Reimbursement')),
                   ('liquidated', _('Liquidated'))
]
