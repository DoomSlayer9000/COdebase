CREATE OR REPLACE FUNCTION My_NV_Function()
 
RETURNS character varying  AS
$BODY$
DECLARE 
 _record RECORD;
 IN_SQL character varying(450);
 cnt integer  ;
BEGIN
  --Define output columns
  FOR _record IN 
   SELECT  c.relname  FROM pg_catalog.pg_class c
                 LEFT JOIN  pg_catalog.pg_inherits   ON (pg_inherits.inhrelid = c.oid) 
                 LEFT JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
            WHERE
               n.nspname='public' AND c.relkind IN ('r','')
               AND c.relname <> 'res_users'
                  AND n.nspname <> 'pg_catalog'
                  AND n.nspname <> 'information_schema'
                  AND n.nspname !~ '^pg_toast'
              AND pg_catalog.pg_table_is_visible(c.oid)
              AND  inhparent   is   null 
            ORDER BY 1
 LOOP
 SELECT count(column_name )  into cnt   FROM information_schema.columns  where table_name = _record.relname and column_name='signature' ;
 IN_SQL := ' ALTER TABLE  ' ||  _record.relname || '  RENAME  signature  TO _signature ; ';
--Build output string
 IF  cnt >  0 THEN
         EXECUTE IN_SQL ;
  END IF;



END LOOP;
 SELECT count(column_name )  into cnt   FROM information_schema.columns  where table_name = 'res_users' and column_name='_signature' ;

 IF  cnt  =  0 THEN
 
 
 ALTER TABLE res_users ADD COLUMN _signature  character varying(128) ;
 END IF;

RETURN 'OK';
 EXCEPTION  WHEN OTHERS THEN   RETURN '1 error';
 
END;
$BODY$ LANGUAGE 'plpgsql' VOLATILE
COST 100;
ALTER FUNCTION My_NV_Function(   ) OWNER TO postgres;
select      My_NV_Function() ;
DROP FUNCTION My_NV_Function(   ) ;

 