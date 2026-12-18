# -*- encoding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2004-2009 Tiny SPRL (<http://tiny.be>).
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
{
    "name" : "DF User Security Restrict Module",
    "version" : "1.1",
    "author" :  'Desoft' ,
    "maintainer" : "Desoft",
    "website": "http://www.desoft.cu",
    "category" : "Tools",
    'complexity': "easy",
    "description": """
Replaces cleartext passwords in the database with a secure hash
===============================================================
Restrict multiple logins of a user
===============================================================
For your existing user base, the removal of the cleartext
passwords occurs immediately when you install df_user_security.

All passwords will be replaced by a secure,  cryptographic
hash, preventing anyone from reading the original password in
the database. It uses sha2 algorithm for password hashes.

Restrict multiple logins  Based on blog site 
http://www.zbeanztech.com/blog/how-restrict-multiple-logins-user-openerp-0

and ideas from base_crypt
                    """,
    "depends" : ["base"  ],
    'init_xml': ["data/df_security_init_data.xml"],
    "data" : [],
    "auto_install": False,
    "installable": True,
   
} 
