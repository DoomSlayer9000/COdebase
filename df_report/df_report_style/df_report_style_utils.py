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

def seleccion_border_width(self, cr, uid, context=None):
    return [('0.1','0.1'),
            ('0.2','0.2'),
            ('0.3','0.3'),
            ('0.4','0.4'),
            ('0.5','0.5'),
            ('1.0','1.0'),
            ('1.5','1.5'),
            ('2.0','2.0'),
            ('2.5','2.5'),
            ('3.0','3.0'),
           ]
 
def seleccion_font_size(self, cr, uid, context=None):
    return [('8','8'),
            ('9','9'),
            ('10','10'),
            ('11','11'),
            ('12','12'),
            ('13','13'),
            ('14','14'),
            ('15','15'),
            ('16','16'),
            ('17','17'),
            ('18','18'),
            ('19','19'),
            ('20','20'),            
           ]
 
def seleccion_text_indent(self, cr, uid, context=None):
    return [('0in','0 in'),
            ('1in','1 in'),
            ('2in','2 in'),
            ('3in','3 in'),
            ('4in','4 in'),
            ('5in','5 in'),
            ('6in','6 in'),
            ('7in','7 in'),
            ('8in','8 in'),
            ('9in','9 in'),
            ('10in','10 in'),
            ('11in','11 in'),
            ('12in','12 in'),
            ('13in','13 in'),
            ('14in','14 in'),
            ('15in','15 in'),
            ('16in','16 in'),
            ('17in','17 in'),
            ('18in','18 in'),
            ('19in','19 in'),
            ('20in','20 in'),
            ('21in','21 in'),
            ('22in','22 in'),
            ('23in','23 in'),
            ('24in','24 in'),
            ('25in','25 in'),
            ]

def seleccion_text_alignment(self, cr, uid, context=None):
    return [('NONE',_('None')),
            ('LEFT',_('Left')),
            ('RIGHT',_('Right')),
            ('JUSTIFY',_('Justify')),
            ('CENTER',_('Center')),                        
            ]
 
def seleccion_color(self, cr, uid, context=None):
    return [('#FFFFFF',_('White')),
            ('#000000',_('Black')),
            ('#000080',_('Navy')),
            ('#0000FF',_('Blue')),
            ('#008000',_('Green')),
            ('#008080',_('Teal')),
            ('#00FF00',_('Lime')),
            ('#00FFFF',_('Aqua')),
            ('#800000',_('Brown')),
            ('#800080',_('Purple')),
            ('#808000',_('Olive')),
            ('#808080',_('Gray')),
            ('#C0C0C0',_('Silver')),
            ('#FF0000',_('Red')),
            ('#FF00FF',_('Fucsia')),
            ('#FFFF00',_('Yellow'))            
            ]

def get_desc_for_seleccion_color(key_color):
    """Result color in letter by key_color"""
    dicc = {'#FFFFFF':_('White'),
            '#000000':_('Black'),
            '#000080':_('Navy'),
            '#0000FF':_('Blue'),
            '#008000':_('Green'),
            '#008080':_('Teal'),
            '#00FF00':_('Lime'),
            '#00FFFF':_('Aqua'),
            '#800000':_('Brown'),
            '#800080':_('Purple'),
            '#808000':_('Olive'),
            '#808080':_('Gray'),
            '#C0C0C0':_('Silver'),
            '#FF0000':_('Red'),
            '#FF00FF':_('Fucsia'),
            '#FFFF00':_('Yellow')            
            }
    return dicc[key_color]

def seleccion_font_name(self, cr, uid, context=None):
    """Font name 
      The only fonts supplied with Adobe's Acrobat reader are the "14 standard fonts". 
      See RML2PDF-USERGUIDE. page 17
    """
    return [('Courier','Courier'),
            ('Courier-Bold','Courier-Bold'),
            ('Courier-BoldObliq','Courier-BoldObliq'),
            ('Courier-Oblique','Courier-Oblique'),
            ('Helvetica','Helvetica'),
            ('Helvetica-Bold','Helvetica-Bold'),
            ('Helvetica-BoldOb','Helvetica-BoldOb'),
            ('Helvetica-Oblique','Helvetica-Oblique'),
            ('Times-Bold','Times-Bold'),
            ('Times-BoldItalic','Times-BoldItalic'),
            ('Times-Italic','Times-Italic'),
            ('Times-Roman','Times-Roman'),
            ('ZapfDingbats','ZapfDingbats')
           ]
  
def seleccion_borders_style(self, cr, uid, context=None):
    return [('NoLines',_('No Lines')),
            ('Borders',_('Borders')), 
            ('Below',_('Line Below')),
            ('AboveBelow',_('Line Above Below')),
            ('Complete',_('Complete')) 
            ]
def get_desc_for_seleccion_borders_style(key_border):
    """Result Border style by key_color"""
    dicc = {'NoLines':_('No Lines'),
            'Borders':_('Borders'),
            'Below':_('Line Below'),
            'AboveBelow':_('Line Above Below'),
            'Complete':_('Complete')
            }
    return dicc[key_border]
    