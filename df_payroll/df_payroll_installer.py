# -*- coding: utf-8 -*-
from osv import fields, osv

class df_payroll_installer(osv.osv_memory):
    _name = 'df.payroll.installer'
    _columns = {
        'name': fields.char('Name', size = 128),
    }
           
    def _create_crosstab_for_reports(self, cr, uid, *args):
        """
        Making a PL/PGSQL function for get the column values for the reports defined on payroll configuration process.
        It obtain the values from the employee's payslip lines.

        @param self: the self object of class Python,
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID.
        @param args: other arguments.
        """

        if self.payroll_crostab_sql:
            cr.execute(self.payroll_crostab_sql)
            
    payroll_crostab_sql="""CREATE OR REPLACE FUNCTION payroll_crosstab(
    ptabla_pivote character varying, 
    pcampo_pivote character varying, 
    pagrupacion character varying,
    pcampo_operacion character varying, 
    poperacion character varying, 
    psqlcolumnas character varying,
    pprefixcolumnname character varying, 
    pfiltro character varying,
    pmaquina character varying,
    potros_campostabla character varying,
    pdef_otros_campostabla character varying)
RETURNS void AS
$BODY$
DECLARE
  tabla_pivote alias for $1;
  campo_pivote alias for $2;
  agrupacion alias for $3;
  campo_operacion alias for $4;
  operacion alias for $5;
  sqlcolumnas alias for $6;
  prefixcolumnname alias for $7;
  filtro alias for $8;
  maquina alias for $9;
  otros_campostabla alias for $10;
  def_otros_campostabla alias for $11;
  clave varchar(20);
  grupo varchar(20);
  campostabla varchar(8000);
  SQL varchar(8000);
  Valor varchar(50);
  transpuesta varchar (100);
  crosstab_grupo refcursor;
  crosstab_cursor refcursor;
  values_otros_campostabla RECORD;
  valores varchar;
BEGIN
  raise notice 'sqlcolumnas = %',sqlcolumnas;
  transpuesta :=  'crosstab_' ||tabla_pivote || maquina;

  if exists (select table_name from information_schema.tables WHERE table_name = transpuesta) then
     SQL := 'drop table ' || transpuesta;
     EXECUTE SQL;
  end if;

  open crosstab_cursor for execute sqlcolumnas;
  
  --campostabla := agrupacion || ' varchar(50) ';
  campostabla := agrupacion || ' varchar(50), ' || def_otros_campostabla;

  LOOP
     fetch crosstab_cursor INTO clave;
     EXIT WHEN NOT FOUND;

     campostabla := campostabla || ', '|| prefixcolumnname || clave || ' numeric';
  END LOOP;

  SQL := 'CREATE TABLE '||transpuesta || '(' || campostabla || ')';

  raise notice 'SQL = %',sql;
  execute(SQL);

  SQL := 'select distinct ' || agrupacion || ' from '|| tabla_pivote;
   if filtro <> '' then
    SQL := SQL ||' where ' || filtro;
  end if;

  raise notice 'AGRUPANDO SQL = %',sql;
  open crosstab_grupo for execute(SQL);

  LOOP
     fetch crosstab_grupo INTO grupo;
     EXIT WHEN NOT FOUND;
     CONTINUE WHEN grupo IS NULL;

     -- Consultando los otros campos que se desea salgan en la tabla
     -- tranpuesta

     SQL := 'SELECT '|| otros_campostabla ||' FROM ' || tabla_pivote || 
            ' WHERE '|| agrupacion || '=''' || grupo || ''' LIMIT 1';

     FOR values_otros_campostabla IN EXECUTE SQL LOOP
       valores = values_otros_campostabla;
       valores = substring(valores from 2 for char_length(valores)-2);
       valores = replace(valores,'"','''');
       --valores = replace(valores,',',' as varchar(50)),cast(');
       --valores = 'cast(' || valores || ' as varchar(50))';
       EXIT;
     END LOOP;
     
     SQL := 'insert into ' || transpuesta || '(' ||agrupacion ||','|| otros_campostabla ||') values(' 
            || format('''%s''',grupo)|| ',' || valores||')';
     execute(SQL);
     
     CLOSE crosstab_cursor;

     open crosstab_cursor for execute(sqlcolumnas);
     
     loop
        fetch crosstab_cursor INTO clave;
        EXIT WHEN NOT FOUND;

    SQL := 'select cast(coalesce(' || operacion || '('|| campo_operacion ||
            '), 0) as varchar(50)) from ' || tabla_pivote || 
            ' where '|| agrupacion || '=''' || grupo || 
            ''' and ' || campo_pivote || '= '''|| clave ||'''' ;

    if filtro <> '' then
           SQL := SQL ||' and ' || filtro;
        end if;

        raise notice 'SQL = %',sql;

        execute SQL into valor;
        
        SQL := 'update ' || transpuesta || ' set '|| prefixcolumnname || clave ||  '= ''' || valor ||
               ''' where ' || agrupacion || '= ''' || grupo || '''';

        raise notice 'SQL = %',sql;
        execute(SQL);
        
     end loop;
  END LOOP;

  close crosstab_cursor;
  close crosstab_grupo;
END;
$BODY$
  LANGUAGE plpgsql VOLATILE;"""
    
df_payroll_installer()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
