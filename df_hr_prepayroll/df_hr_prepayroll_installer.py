# -*- coding: utf-8 -*-
from osv import fields, osv

class df_hr_prepayroll_installer(osv.osv_memory):
    """
         Solution of Desoft that creates the amounts of wine laid in vats for aging 
         procedures for the calculation of the closing of prepayroll.
    """
    _name = 'df.hr.prepayroll.installer'
    _columns = {
        'name': fields.char('Name', size = 128),
    }
    
    def _create_procedure_calculate_prepayroll(self, cr, uid, *args):
        """
             Execute the appropriate function for the creation of the procedure 
             of the calculation of the prepayroll in dependence of the state of 
             installation of the subsidy modules and holidays.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.           
            :param *args: User defined arguments 
                            
        """
        if self.calculate_prepayroll and self.pool.get('ir.module.module').search(cr,uid,[('name','=','df_hr_holidays'),('state','=','installed')]) and self.pool.get('ir.module.module').search(cr,uid,[('name','=','df_hr_subsidy'),('state','=','installed')]):
            cr.execute(self.calculate_prepayroll)
        else:
            if self.calculate_prepayroll_vac and self.pool.get('ir.module.module').search(cr,uid,[('name','=','df_hr_holidays'),('state','=','installed')]):
                cr.execute(self.calculate_prepayroll_vac)
            elif self.calculate_prepayroll_sub and self.pool.get('ir.module.module').search(cr,uid,[('name','=','df_hr_subsidy'),('state','=','installed')]):
                cr.execute(self.calculate_prepayroll_sub)
            elif self.calculate_prepayroll1:
                cr.execute(self.calculate_prepayroll1)                
           
    def _create_functions_for_prepayroll(self, cr, uid, *args):
        """
             Execute the appropriate functions to create the related procedures to the closing of prepayroll.
            
            :param self: the self object of class Python,
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later.           
            :param *args: User defined arguments 
                            
        """
        if self.active_payroll_movement:
            cr.execute(self.active_payroll_movement)
            
        if self.get_certificate:
            cr.execute(self.get_certificate)
            
        if self.cm_common_hospital_time:
            cr.execute(self.cm_common_hospital_time)
            
        if self.cm_common_house_time:
            cr.execute(self.cm_common_house_time)
            
        if self.cm_prof_hospital_time:
            cr.execute(self.cm_prof_hospital_time)
            
        if self.cm_prof_house_time:
            cr.execute(self.cm_prof_house_time)
            
        if self.contract_workable_day:
            cr.execute(self.contract_workable_day)
            
        if self.interruption_time:
            cr.execute(self.interruption_time)
            
        if self.lm_quantity_hour:
            cr.execute(self.lm_quantity_hour)
            
        if self.no_worked_time:
            cr.execute(self.no_worked_time)
            
        if self.nocturnal_hours16:
            cr.execute(self.nocturnal_hours16)
            
        if self.nocturnal_hours8:
            cr.execute(self.nocturnal_hours8)
            
        if self.other_incidences:
            cr.execute(self.other_incidences)
            
        if self.reclamation_amount_to_discount:
            cr.execute(self.reclamation_amount_to_discount)
            
        if self.reclamation_amount_to_pay:
            cr.execute(self.reclamation_amount_to_pay)
            
        if self.reclamation_time_to_discount:
            cr.execute(self.reclamation_time_to_discount)
            
        if self.reclamation_time_to_pay:
            cr.execute(self.reclamation_time_to_pay)
            
        if self.resolution_time:
            cr.execute(self.resolution_time)
            
        if self.saturday70_time:
            cr.execute(self.saturday70_time)
            
        if self.unp_hours_time:
            cr.execute(self.unp_hours_time) 
            
        if self.unp_min_time:
            cr.execute(self.unp_min_time)
            
        if self.account_amount:
            cr.execute(self.account_amount)                   
            
    active_payroll_movement="""CREATE OR REPLACE FUNCTION "public"."get_active_payroll_movement" (_contract_id integer, _employee_id integer, _date date) RETURNS integer AS
$body$
DECLARE _mov_id INTEGER;
BEGIN


  select qry.id into _mov_id
  from (
    select hr_payroll_mov.id, hr_payroll_mov.contract_id, hr_payroll_mov.employee_id, hr_payroll_mov.date, hr_payroll_mov_type.name
    from df_hr_payroll_movement hr_payroll_mov
    inner join df_hr_classifier_payroll_movement_type hr_payroll_mov_type on (hr_payroll_mov_type.id = hr_payroll_mov.type_id)
    where hr_payroll_mov.employee_id = _employee_id and hr_payroll_mov.contract_id = _contract_id and hr_payroll_mov_type.name <> 'Baja'
    order by hr_payroll_mov.date desc
  ) qry
  where qry.date <= _date
  limit 1;
  
  if _mov_id is null then
    select qry.id into _mov_id
    from (
      select hr_payroll_mov.id, hr_payroll_mov.contract_id, hr_payroll_mov.employee_id, hr_payroll_mov.date, hr_payroll_mov_type.name
      from df_hr_payroll_movement hr_payroll_mov
      inner join df_hr_classifier_payroll_movement_type hr_payroll_mov_type on (hr_payroll_mov_type.id = hr_payroll_mov.type_id)
      where hr_payroll_mov.employee_id = _employee_id and hr_payroll_mov.contract_id = _contract_id and hr_payroll_mov_type.name <> 'Baja'
      order by hr_payroll_mov.date
    ) qry
    where qry.date >= _date
    limit 1;
  end if;
  
  return COALESCE(_mov_id, NULL);
END;
$body$
LANGUAGE 'plpgsql' VOLATILE CALLED ON NULL INPUT SECURITY INVOKER;"""

    get_certificate="""CREATE OR REPLACE FUNCTION "public"."get_certificate" (_attendance_id integer) RETURNS numeric AS
$body$
DECLARE
  result numeric(10,4);
BEGIN
    select sum(case when tsi.quantity_hour is null then 0 else tsi.quantity_hour end) into result
    from public.df_hr_timesheet_incidence tsi
    where tsi.attendance_id = _attendance_id
      and tsi.reason_code = 'CM'; 
    
    return case when result is null then 0 else result end;
END;
$body$
LANGUAGE 'plpgsql' VOLATILE CALLED ON NULL INPUT SECURITY INVOKER;"""

    cm_common_hospital_time="""CREATE OR REPLACE FUNCTION "public"."get_cm_common_hospital_time" (_attendance_id integer) RETURNS numeric AS
$body$
DECLARE
  result numeric(10,4);
BEGIN
    select sum(case when tsi.quantity_hour is null then 0 else tsi.quantity_hour end) into result
    from public.df_hr_timesheet_incidence tsi
    inner join public.df_hr_subsidy_medical_certificate hr_sub_med_cer ON (hr_sub_med_cer.employee_id = tsi.employee_id)
    where tsi.attendance_id = _attendance_id
      and tsi.reason_code = 'CM'
      and hr_sub_med_cer.common
      and (hr_sub_med_cer.hospitalized and (tsi.date BETWEEN hr_sub_med_cer.start_date_hospitalized and hr_sub_med_cer.end_date_hospitalized)); 
    
    return case when result is null then 0 else result end;
END;
$body$
LANGUAGE 'plpgsql' VOLATILE CALLED ON NULL INPUT SECURITY INVOKER;"""

    cm_common_house_time="""CREATE OR REPLACE FUNCTION "public"."get_cm_common_house_time" (_attendance_id integer) RETURNS numeric AS
$body$
DECLARE
  result numeric(10,4);
BEGIN
    select sum(case when tsi.quantity_hour is null then 0 else tsi.quantity_hour end) into result
    from public.df_hr_timesheet_incidence tsi
    inner join public.df_hr_subsidy_medical_certificate hr_sub_med_cer ON (hr_sub_med_cer.employee_id = tsi.employee_id)
    where tsi.attendance_id = _attendance_id
      and tsi.reason_code = 'CM'
      and hr_sub_med_cer.common
      and (not hr_sub_med_cer.hospitalized or (hr_sub_med_cer.hospitalized and not (tsi.date BETWEEN hr_sub_med_cer.start_date_hospitalized and hr_sub_med_cer.end_date_hospitalized))); 
    
    return case when result is null then 0 else result end;
END;
$body$
LANGUAGE 'plpgsql' VOLATILE CALLED ON NULL INPUT SECURITY INVOKER;"""

    cm_prof_hospital_time="""CREATE OR REPLACE FUNCTION "public"."get_cm_prof_hospital_time" (_attendance_id integer) RETURNS numeric AS
$body$
DECLARE
  result numeric(10,4);
BEGIN
    select sum(case when tsi.quantity_hour is null then 0 else tsi.quantity_hour end) into result
    from public.df_hr_timesheet_incidence tsi
    inner join public.df_hr_subsidy_medical_certificate hr_sub_med_cer ON (hr_sub_med_cer.employee_id = tsi.employee_id)
    where tsi.attendance_id = _attendance_id
      and tsi.reason_code = 'CM'
      and hr_sub_med_cer.professional
      and (hr_sub_med_cer.hospitalized and (tsi.date BETWEEN hr_sub_med_cer.start_date_hospitalized and hr_sub_med_cer.end_date_hospitalized)); 
    
    return case when result is null then 0 else result end;
END;
$body$
LANGUAGE 'plpgsql' VOLATILE CALLED ON NULL INPUT SECURITY INVOKER;"""

    cm_prof_house_time="""CREATE OR REPLACE FUNCTION "public"."get_cm_prof_house_time" (_attendance_id integer) RETURNS numeric AS
$body$
DECLARE
  result numeric(10,4);
BEGIN
    select sum(case when tsi.quantity_hour is null then 0 else tsi.quantity_hour end) into result
    from public.df_hr_timesheet_incidence tsi
    inner join public.df_hr_subsidy_medical_certificate hr_sub_med_cer ON (hr_sub_med_cer.employee_id = tsi.employee_id)
    where tsi.attendance_id = _attendance_id
      and tsi.reason_code = 'CM'
      and hr_sub_med_cer.professional
      and (not hr_sub_med_cer.hospitalized or (hr_sub_med_cer.hospitalized and not (tsi.date BETWEEN hr_sub_med_cer.start_date_hospitalized and hr_sub_med_cer.end_date_hospitalized))); 
    
    return case when result is null then 0 else result end;
END;
$body$
LANGUAGE 'plpgsql' VOLATILE CALLED ON NULL INPUT SECURITY INVOKER;"""

    contract_workable_day="""CREATE OR REPLACE FUNCTION "public"."get_contract_workable_day" (_contract_id integer, _finicio date, _ffin date) RETURNS integer AS
$body$
DECLARE 
  _working_day INTEGER;
BEGIN

  select 0 into _working_day;
  
  select sum(case when rca.worked_time is null or  rca.worked_time = 0 then 0 else 1 end) into _working_day
  from resource_calendar_attendance rca
  inner join df_hr_timesheet_attendance tsa on (tsa.shift_id = rca.id)
  inner join hr_contract hr_contr on (tsa.contract_id = hr_contr.id)
  where hr_contr.id = _contract_id 
    and tsa."date" between _finicio and _ffin;

  return _working_day;  
END;
$body$
LANGUAGE 'plpgsql' VOLATILE CALLED ON NULL INPUT SECURITY INVOKER;"""

    interruption_time="""CREATE OR REPLACE FUNCTION "public"."get_interruption_time" (_attendance_id integer) RETURNS numeric AS
$body$
DECLARE
  result numeric(10,4);
BEGIN
    select sum(case when tsi.quantity_hour is null then 0 else tsi.quantity_hour end) into result
    from public.df_hr_timesheet_incidence tsi
    where tsi.attendance_id = _attendance_id
      and tsi.reason_code in ('IL','IL60');
    
    return case when result is null then 0 else result end;
END;
$body$
LANGUAGE 'plpgsql' VOLATILE CALLED ON NULL INPUT SECURITY INVOKER;"""

    lm_quantity_hour="""CREATE OR REPLACE FUNCTION "public"."get_lm_quantity_hour" (_fecha date, _employee_id integer) RETURNS integer AS
$body$
DECLARE 
  _lm_qty_hour numeric;
BEGIN

  SELECT sum(case when tsi.quantity_hour is null then 0 else tsi.quantity_hour end) into _lm_qty_hour
  FROM public.df_hr_subsidy_maternity_license hr_sub_lic
    INNER JOIN public.df_hr_timesheet_attendance tsa ON (hr_sub_lic.employee_id = tsa.employee_id and hr_sub_lic.report_date = tsa.date)
    INNER JOIN public.df_hr_timesheet_incidence tsi ON (tsi.employee_id = hr_sub_lic.employee_id and tsi.reason_code = 'LM' and tsi.date between hr_sub_lic.start_date and hr_sub_lic.end_date)
  WHERE tsa.date = _fecha 
    and tsi.employee_id = _employee_id
  GROUP BY tsi.employee_id;

  return case when _lm_qty_hour is null then 0 else _lm_qty_hour end;
  
END;
$body$
LANGUAGE 'plpgsql' VOLATILE CALLED ON NULL INPUT SECURITY INVOKER;"""

    no_worked_time="""CREATE OR REPLACE FUNCTION "public"."get_no_worked_time" (_attendance_id integer) RETURNS numeric AS
$body$
DECLARE
  result numeric(10,4);
BEGIN
    select sum(case when tsi.quantity_hour is null then 0 else tsi.quantity_hour end) into result
    from public.df_hr_timesheet_incidence tsi
    where tsi.attendance_id = _attendance_id;
    
    return case when result is null then 0 else result end;
END;
$body$
LANGUAGE 'plpgsql' VOLATILE CALLED ON NULL INPUT SECURITY INVOKER;"""

    nocturnal_hours16="""CREATE OR REPLACE FUNCTION "public"."get_nocturnal_hours16" (_attendance_id integer) RETURNS numeric AS
$body$
DECLARE
  result numeric(10,4);
BEGIN
 
    select sum(case when hr_noc_rank.rank_tax = 0.16 and hr_noc_rep.quantity_hour is not null then hr_noc_rep.quantity_hour else 0 end) into result
    from public.df_hr_timesheet_attendance tsa
        INNER JOIN public.df_hr_nocturnal_report hr_noc_rep ON (hr_noc_rep.date = tsa.date and hr_noc_rep.employee_id = tsa.employee_id)
        INNER JOIN public.df_hr_classifier_nocturnal_rank hr_noc_rank ON (hr_noc_rep.nocturnal_rank_id = hr_noc_rank.id)
    where tsa.id = _attendance_id;
    
    return case when result is null then 0 else result end;
END;
$body$
LANGUAGE 'plpgsql' VOLATILE CALLED ON NULL INPUT SECURITY INVOKER;"""

    nocturnal_hours8="""CREATE OR REPLACE FUNCTION "public"."get_nocturnal_hours8" (_attendance_id integer) RETURNS numeric AS
$body$
DECLARE
  result numeric(10,4);
BEGIN
 
    select sum(case when hr_noc_rank.rank_tax = 0.08 and hr_noc_rep.quantity_hour is not null then hr_noc_rep.quantity_hour else 0 end) into result
    from public.df_hr_timesheet_attendance tsa
        INNER JOIN public.df_hr_nocturnal_report hr_noc_rep ON (hr_noc_rep.date = tsa.date and hr_noc_rep.employee_id = tsa.employee_id)
        INNER JOIN public.df_hr_classifier_nocturnal_rank hr_noc_rank ON (hr_noc_rep.nocturnal_rank_id = hr_noc_rank.id)
    where tsa.id = _attendance_id;
    
    return case when result is null then 0 else result end;
END;
$body$
LANGUAGE 'plpgsql' VOLATILE CALLED ON NULL INPUT SECURITY INVOKER;"""

    other_incidences="""CREATE OR REPLACE FUNCTION "public"."get_other_incidences" (_finic date, _ffin date, _employee_id integer, _contract_id integer, _mov_id integer, _cc_id integer) RETURNS varchar AS
$body$
DECLARE 
  _other_qty_hour varchar;
  _record record;  
BEGIN

  
  select '' into _other_qty_hour;
 
  if _mov_id is not null then
    for _record in 
      SELECT 
        (tsi.reason_id || ':' || sum(tsi.quantity_hour)) as other_qty_hour
      FROM public.account_analytic_account aaa
        INNER JOIN public.df_hr_timesheet_attendance tsa ON (aaa.id = tsa.account_id)
        INNER JOIN public.hr_employee hr_emp ON (tsa.employee_id = hr_emp.id)
        LEFT OUTER JOIN public.df_hr_timesheet_incidence tsi ON (tsa.id = tsi.attendance_id)
        LEFT OUTER JOIN public.hr_action_reason hr_ar ON (tsi.reason_id = hr_ar.id)
        LEFT OUTER JOIN public.hr_contract hr_contr ON (hr_contr.id = tsa.contract_id)
        LEFT OUTER JOIN public.df_hr_payroll_movement hr_pm ON (hr_pm.id = public.get_active_payroll_movement(tsa.contract_id, tsa.employee_id, tsa.date)) 
        LEFT OUTER JOIN public.df_hr_classifier_payroll_movement_type hr_cpmt ON (hr_cpmt.id = hr_pm.type_id)    
      WHERE tsa.date between _finic and _ffin
        and tsa.employee_id = _employee_id
        and tsa.contract_id = _contract_id
        and aaa.id = _cc_id
        and public.get_active_payroll_movement(tsa.contract_id, tsa.employee_id, tsa.date) = _mov_id
        and coalesce(hr_cpmt.name, '') != 'Baja'
        and hr_ar.type = 'deduct' 
        and hr_ar.to_be_pay = True 
        and hr_ar.code not in ('VAC','LM','RSM','CM','IL','IL60','S70')
      GROUP BY 
        tsa.employee_id,
        tsa.contract_id, 
        public.get_active_payroll_movement(tsa.contract_id, tsa.employee_id, tsa.date),
        aaa.id,
        tsi.reason_id
    LOOP
      _other_qty_hour =  coalesce(_other_qty_hour,'') ||
        case when length(coalesce(_other_qty_hour,'')) > 0 then ',' else '' end ||
        _record.other_qty_hour;
    END LOOP;
  end if;
    
  return coalesce(_other_qty_hour, '');
  
END;
$body$
LANGUAGE 'plpgsql' VOLATILE CALLED ON NULL INPUT SECURITY INVOKER;"""

    reclamation_amount_to_discount="""CREATE OR REPLACE FUNCTION "public"."get_reclamation_amount_to_discount" (_attendance_id integer) RETURNS numeric AS
$body$
DECLARE
  result numeric(10,4);
BEGIN
 
    select sum(case when hr_pp_rec.type = 'to_be_discount' then hr_pra.amount else 0 end) into result
    from public.df_hr_timesheet_attendance tsa
        INNER JOIN public.df_hr_prepayroll_reclamation hr_pp_rec ON (hr_pp_rec.date = tsa.date and hr_pp_rec.employee_id = tsa.employee_id)
        INNER JOIN public.df_hr_prepayroll_reclamation_amount hr_pra ON (hr_pra.reclamation_id = hr_pp_rec.id)
    where tsa.id = _attendance_id;
    
    return case when result is null then 0 else result end;
END;
$body$
LANGUAGE 'plpgsql' VOLATILE CALLED ON NULL INPUT SECURITY INVOKER;"""

    reclamation_amount_to_pay="""CREATE OR REPLACE FUNCTION "public"."get_reclamation_amount_to_pay" (_attendance_id integer) RETURNS numeric AS
$body$
DECLARE
  result numeric(10,4);
BEGIN
 
    select sum(case when hr_pp_rec.type = 'to_be_pay' then hr_pra.amount else 0 end) into result
    from public.df_hr_timesheet_attendance tsa
        INNER JOIN public.df_hr_prepayroll_reclamation hr_pp_rec ON (hr_pp_rec.date = tsa.date and hr_pp_rec.employee_id = tsa.employee_id)
        INNER JOIN public.df_hr_prepayroll_reclamation_amount hr_pra ON (hr_pra.reclamation_id = hr_pp_rec.id)
    where tsa.id = _attendance_id;
    
    return case when result is null then 0 else result end;
END;
$body$
LANGUAGE 'plpgsql' VOLATILE CALLED ON NULL INPUT SECURITY INVOKER;"""

    reclamation_time_to_discount="""CREATE OR REPLACE FUNCTION "public"."get_reclamation_time_to_discount" (_attendance_id integer) RETURNS numeric AS
$body$
DECLARE
  result numeric(10,4);
BEGIN
 
    select sum(case when hr_pp_rec.type = 'to_be_discount' then hr_prt.hours else 0 end) into result
    from public.df_hr_timesheet_attendance tsa
        INNER JOIN public.df_hr_prepayroll_reclamation hr_pp_rec ON (hr_pp_rec.date = tsa.date and hr_pp_rec.employee_id = tsa.employee_id)
        INNER JOIN public.df_hr_prepayroll_reclamation_time hr_prt ON (hr_prt.reclamation_id = hr_pp_rec.id)
    where tsa.id = _attendance_id;
    
    return case when result is null then 0 else result end;
END;
$body$
LANGUAGE 'plpgsql' VOLATILE CALLED ON NULL INPUT SECURITY INVOKER;"""

    reclamation_time_to_pay="""CREATE OR REPLACE FUNCTION "public"."get_reclamation_time_to_pay" (_attendance_id integer) RETURNS numeric AS
$body$
DECLARE
  result numeric(10,4);
BEGIN
 
    select sum(case when hr_pp_rec.type = 'to_be_pay' then hr_prt.hours else 0 end) into result
    from public.df_hr_timesheet_attendance tsa
        INNER JOIN public.df_hr_prepayroll_reclamation hr_pp_rec ON (hr_pp_rec.date = tsa.date and hr_pp_rec.employee_id = tsa.employee_id)
        INNER JOIN public.df_hr_prepayroll_reclamation_time hr_prt ON (hr_prt.reclamation_id = hr_pp_rec.id)
    where tsa.id = _attendance_id;
    
    return case when result is null then 0 else result end;
END;
$body$
LANGUAGE 'plpgsql' VOLATILE CALLED ON NULL INPUT SECURITY INVOKER;"""

    resolution_time="""CREATE OR REPLACE FUNCTION "public"."get_resolution_time" (_attendance_id integer) RETURNS numeric AS
$body$
DECLARE
  result numeric(10,4);
BEGIN
    select sum(case when tsi.quantity_hour is null then 0 else tsi.quantity_hour end) into result
    from public.df_hr_timesheet_incidence tsi
    where tsi.attendance_id = _attendance_id
      and tsi.reason_code = 'RSM';
    
    return case when result is null then 0 else result end;
END;
$body$
LANGUAGE 'plpgsql' VOLATILE CALLED ON NULL INPUT SECURITY INVOKER;"""

    saturday70_time="""CREATE OR REPLACE FUNCTION "public"."get_saturday70_time" (_attendance_id integer) RETURNS numeric AS
$body$
DECLARE
  result numeric(10,4);
BEGIN
    select sum(case when tsi.quantity_hour is null then 0 else tsi.quantity_hour end) into result
    from public.df_hr_timesheet_incidence tsi
    where tsi.attendance_id = _attendance_id
      and tsi.reason_code = 'S70';
    
    return case when result is null then 0 else result end;
END;
$body$
LANGUAGE 'plpgsql' VOLATILE CALLED ON NULL INPUT SECURITY INVOKER;"""

    unp_hours_time="""CREATE OR REPLACE FUNCTION "public"."get_unp_hours_time" (_attendance_id integer) RETURNS numeric AS
$body$
DECLARE
  result numeric(10,4);
BEGIN
    select sum(case when tsi.quantity_hour is null then 0 else tsi.quantity_hour end) into result
    from public.df_hr_timesheet_incidence tsi
    where tsi.attendance_id = _attendance_id 
      and tsi.quantity_hour >= 1
      and tsi.reason_code in ('IMP','LLTI','SAI');
    
    return case when result is null then 0 else result end;
END;
$body$
LANGUAGE 'plpgsql' VOLATILE CALLED ON NULL INPUT SECURITY INVOKER;"""

    unp_min_time="""CREATE OR REPLACE FUNCTION "public"."get_unp_min_time" (_attendance_id integer) RETURNS numeric AS
$body$
DECLARE
  result numeric(10,4);
BEGIN
    select sum(case when tsi.quantity_hour is null then 0 else tsi.quantity_hour end) into result
    from public.df_hr_timesheet_incidence tsi
    where tsi.attendance_id = _attendance_id 
      and tsi.quantity_hour < 1
      and tsi.reason_code in ('IMP','LLTI','SAI');
    
    return case when result is null then 0 else result end;
END;
$body$
LANGUAGE 'plpgsql' VOLATILE CALLED ON NULL INPUT SECURITY INVOKER;"""

    calculate_prepayroll="""CREATE OR REPLACE FUNCTION "public"."calculate_prepayroll" (_finicio date, _ffin date, out employee_id integer, out contract_id integer, out mov_id integer, out cc integer, out _employee_name varchar, out _method_pay varchar, out _work_time_daily integer, out work_days_cc integer, out work_days_contract integer, out percent_cc numeric, out work_day_month integer, out adj_days numeric, out work_days_adjust_cc numeric, out work_time_cc double precision, out work_time_month double precision, out time_day double precision, out worked_time numeric, out no_worked_time numeric, out worked_days bigint, out not_worked_days bigint, out other_time_to_pay numeric, out other_amount_to_pay numeric, out other_time_to_discount numeric, out other_amount_to_discount numeric, out interruptions numeric, out saturdays70 numeric, out resolution numeric, out unp_min numeric, out unp_hours numeric, out extra_hours double precision, out nocturnal_hours8 numeric, out nocturnal_hours16 numeric, out other_incidences varchar, out vacations numeric, out license bigint, out cm_common_house numeric, out cm_prof_house numeric, out cm_common_hospital numeric, out cm_prof_hospital numeric, out certificate numeric) RETURNS SETOF record AS
$body$
SELECT 
        tsa.employee_id,
        tsa.contract_id,
        public.get_active_payroll_movement(tsa.contract_id, tsa.employee_id, tsa.date) mov_id,
        aaa.id as cc,
        hr_emp.full_name,
        hr_contr.method_pay,
        hr_contr.work_time_daily::integer, 
        sum(case when rca.worked_time is not null and rca.worked_time != 0 then 1 else 0 end)::integer as work_days_cc,
        public.get_contract_workable_day(tsa.contract_id, $1, $2) as work_days_contract,    
        case when public.get_contract_workable_day(tsa.contract_id, $1, $2) = 0 then 0 else (sum(case when rca.worked_time is not null and rca.worked_time != 0 then 1 else 0 end)::numeric(8,4)/public.get_contract_workable_day(tsa.contract_id, $1, $2)::numeric(8,4))::numeric(8,4) end as percent_cc,
        case when hr_contr.method_pay = 'salaried' then hr_contr.work_day_month else 0 end as work_day_month,
        (case when hr_contr.method_pay = 'salaried' then hr_contr.work_day_month else 0 end - public.get_contract_workable_day(tsa.contract_id, $1, $2)) *  case when public.get_contract_workable_day(tsa.contract_id, $1, $2) = 0 then 0 else (sum(case when rca.worked_time is not null and rca.worked_time != 0 then 1 else 0 end)::numeric(8,4)/public.get_contract_workable_day(tsa.contract_id, $1, $2)::numeric(8,4))::numeric(8,4) end as adj_days,
        sum(case when rca.worked_time is not null and rca.worked_time != 0 then 1 else 0 end) + (case when hr_contr.method_pay = 'salaried' then hr_contr.work_day_month else 0 end - public.get_contract_workable_day(tsa.contract_id, $1, $2)) *  case when public.get_contract_workable_day(tsa.contract_id, $1, $2) = 0 then 0 else (sum(case when rca.worked_time is not null and rca.worked_time != 0 then 1 else 0 end)::numeric(8,4)/public.get_contract_workable_day(tsa.contract_id, $1, $2)::numeric(8,4))::numeric(8,4) end as work_days_adjust_cc,
        (sum(case when rca.worked_time is not null and rca.worked_time != 0 then 1 else 0 end) + (case when hr_contr.method_pay = 'salaried' then hr_contr.work_day_month else 0 end - public.get_contract_workable_day(tsa.contract_id, $1, $2)) *  case when public.get_contract_workable_day(tsa.contract_id, $1, $2) = 0 then 0 else (sum(case when rca.worked_time is not null and rca.worked_time != 0 then 1 else 0 end)::numeric(8,4)/public.get_contract_workable_day(tsa.contract_id, $1, $2)::numeric(8,4))::numeric(8,4) end) * case when hr_contr.method_pay = 'salaried' then hr_contr.work_time_month/hr_contr.work_day_month else 0 end as work_time_cc,    
        case when hr_contr.method_pay = 'salaried' then hr_contr.work_time_month else 0 end as work_time_month,
        case when hr_contr.method_pay = 'salaried' then hr_contr.work_time_month/hr_contr.work_day_month else 0 end time_day,
        sum(case when tsa.worked_time is null then 0 else tsa.worked_time end) as worked_time,
        sum(public.get_no_worked_time(tsa.id)) as no_worked_time,
        sum(case when tsa.worked_time is not null and tsa.worked_time != 0 then 1 else 0 end) as worked_days,
        sum(case when tsa.worked_time is not null and tsa.worked_time = 0 and rca.worked_time != 0.0 then 1 else 0 end) as not_worked_days,
        sum(public.get_reclamation_time_to_pay(tsa.id)) as other_time_to_pay,
        sum(public.get_reclamation_amount_to_pay(tsa.id)) as other_amount_to_pay,
        sum(public.get_reclamation_time_to_discount(tsa.id)) as other_time_to_discount,
        sum(public.get_reclamation_amount_to_discount(tsa.id)) as other_amount_to_discount,    
        sum(public.get_interruption_time(tsa.id)) as interruptions,
        sum(public.get_saturday70_time(tsa.id)) as saturdays70,
        sum(public.get_resolution_time(tsa.id)) as resolution,
        sum(public.get_unp_min_time(tsa.id)) as unp_min,
        sum(public.get_unp_hours_time(tsa.id)) as unp_hours,
        sum(case when hr_ext_hour.hours_to_be_pay is null then 0 else hr_ext_hour.hours_to_be_pay end) as extra_hours,
        sum(public.get_nocturnal_hours8(tsa.id)) as nocturnal_hours8,
        sum(public.get_nocturnal_hours16(tsa.id)) as nocturnal_hours16,
        public.get_other_incidences($1, $2, tsa.employee_id, tsa.contract_id, public.get_active_payroll_movement(tsa.contract_id, tsa.employee_id, tsa.date), aaa.id)::varchar(128) as other_incidences,
        sum(case when hr_hol_req.state = 'validate' and tsa.incidences != 'No contratado' then hr_hol_req.business_days else 0 end) as vacations,
        sum(public.get_lm_quantity_hour(tsa.date, tsa.employee_id)) as license,
        sum(public.get_cm_common_house_time(tsa.id)) as cm_common_house,
        sum(public.get_cm_prof_house_time(tsa.id)) as cm_prof_house,
        sum(public.get_cm_common_hospital_time(tsa.id)) as cm_common_hospital,
        sum(public.get_cm_prof_hospital_time(tsa.id)) as cm_prof_hospital,
        sum(public.get_certificate(tsa.id)) as certificate
    FROM
        public.df_hr_timesheet_attendance tsa
        INNER JOIN public.account_analytic_account aaa ON (aaa.id = tsa.account_id)
        INNER JOIN public.hr_employee hr_emp ON (tsa.employee_id = hr_emp.id)
        LEFT OUTER JOIN public.hr_contract hr_contr ON (hr_contr.id = tsa.contract_id)
        LEFT OUTER JOIN public.df_hr_payroll_movement hr_pm ON (hr_pm.id = public.get_active_payroll_movement(tsa.contract_id, tsa.employee_id, tsa.date)) 
        LEFT OUTER JOIN public.df_hr_classifier_payroll_movement_type hr_cpmt ON (hr_cpmt.id = hr_pm.type_id)    
        LEFT OUTER JOIN public.df_hr_holidays_vacation_request hr_hol_req ON (hr_hol_req.reporting_date = tsa.date and hr_hol_req.employee_id = tsa.employee_id)
        LEFT OUTER JOIN public.df_hr_extra_hour hr_ext_hour ON (hr_ext_hour.date = tsa.date and hr_ext_hour.contract_id = tsa.contract_id)    
        LEFT OUTER JOIN resource_calendar_attendance rca on (tsa.shift_id = rca.id)    
      WHERE tsa.date between $1 and $2
      GROUP BY 
        tsa.employee_id,
        tsa.contract_id, 
        public.get_active_payroll_movement(tsa.contract_id, tsa.employee_id, tsa.date),
        public.get_other_incidences($1, $2, tsa.employee_id, tsa.contract_id, public.get_active_payroll_movement(tsa.contract_id, tsa.employee_id, tsa.date), aaa.id),
        aaa.id,
        hr_emp.full_name,
        hr_contr.method_pay,
        hr_contr.work_day_month,
        hr_contr.work_time_month,
        hr_contr.work_time_daily 
      ORDER BY tsa.employee_id, tsa.contract_id, public.get_active_payroll_movement(tsa.contract_id, tsa.employee_id, tsa.date);
$body$
LANGUAGE 'sql' VOLATILE RETURNS NULL ON NULL INPUT SECURITY INVOKER;"""

    calculate_prepayroll_sub="""CREATE OR REPLACE FUNCTION "public"."calculate_prepayroll" (_finicio date, _ffin date, out employee_id integer, out contract_id integer, out mov_id integer, out cc integer, out _employee_name varchar, out _method_pay varchar, out _work_time_daily integer, out work_days_cc integer, out work_days_contract integer, out percent_cc numeric, out work_day_month integer, out adj_days numeric, out work_days_adjust_cc numeric, out work_time_cc double precision, out work_time_month double precision, out time_day double precision, out worked_time numeric, out no_worked_time numeric, out worked_days bigint, out not_worked_days bigint, out other_time_to_pay numeric, out other_amount_to_pay numeric, out other_time_to_discount numeric, out other_amount_to_discount numeric, out interruptions numeric, out saturdays70 numeric, out resolution numeric, out unp_min numeric, out unp_hours numeric, out extra_hours double precision, out nocturnal_hours8 numeric, out nocturnal_hours16 numeric, out other_incidences varchar, out license bigint, out cm_common_house numeric, out cm_prof_house numeric, out cm_common_hospital numeric, out cm_prof_hospital numeric, out certificate numeric) RETURNS SETOF record AS
$body$
SELECT 
        tsa.employee_id,
        tsa.contract_id,
        public.get_active_payroll_movement(tsa.contract_id, tsa.employee_id, tsa.date) mov_id,
        aaa.id as cc,
        hr_emp.full_name,
        hr_contr.method_pay,
        hr_contr.work_time_daily::integer, 
        sum(case when rca.worked_time is not null and rca.worked_time != 0 then 1 else 0 end)::integer as work_days_cc,
        public.get_contract_workable_day(tsa.contract_id, $1, $2) as work_days_contract,    
        case when public.get_contract_workable_day(tsa.contract_id, $1, $2) = 0 then 0 else (sum(case when rca.worked_time is not null and rca.worked_time != 0 then 1 else 0 end)::numeric(8,4)/public.get_contract_workable_day(tsa.contract_id, $1, $2)::numeric(8,4))::numeric(8,4) end as percent_cc,
        case when hr_contr.method_pay = 'salaried' then hr_contr.work_day_month else 0 end as work_day_month,
        (case when hr_contr.method_pay = 'salaried' then hr_contr.work_day_month else 0 end - public.get_contract_workable_day(tsa.contract_id, $1, $2)) *  case when public.get_contract_workable_day(tsa.contract_id, $1, $2) = 0 then 0 else (sum(case when rca.worked_time is not null and rca.worked_time != 0 then 1 else 0 end)::numeric(8,4)/public.get_contract_workable_day(tsa.contract_id, $1, $2)::numeric(8,4))::numeric(8,4) end as adj_days,
        sum(case when rca.worked_time is not null and rca.worked_time != 0 then 1 else 0 end) + (case when hr_contr.method_pay = 'salaried' then hr_contr.work_day_month else 0 end - public.get_contract_workable_day(tsa.contract_id, $1, $2)) *  case when public.get_contract_workable_day(tsa.contract_id, $1, $2) = 0 then 0 else (sum(case when rca.worked_time is not null and rca.worked_time != 0 then 1 else 0 end)::numeric(8,4)/public.get_contract_workable_day(tsa.contract_id, $1, $2)::numeric(8,4))::numeric(8,4) end as work_days_adjust_cc,
        (sum(case when rca.worked_time is not null and rca.worked_time != 0 then 1 else 0 end) + (case when hr_contr.method_pay = 'salaried' then hr_contr.work_day_month else 0 end - public.get_contract_workable_day(tsa.contract_id, $1, $2)) *  case when public.get_contract_workable_day(tsa.contract_id, $1, $2) = 0 then 0 else (sum(case when rca.worked_time is not null and rca.worked_time != 0 then 1 else 0 end)::numeric(8,4)/public.get_contract_workable_day(tsa.contract_id, $1, $2)::numeric(8,4))::numeric(8,4) end) * case when hr_contr.method_pay = 'salaried' then hr_contr.work_time_month/hr_contr.work_day_month else 0 end as work_time_cc,    
        case when hr_contr.method_pay = 'salaried' then hr_contr.work_time_month else 0 end as work_time_month,
        case when hr_contr.method_pay = 'salaried' then hr_contr.work_time_month/hr_contr.work_day_month else 0 end time_day,
        sum(case when tsa.worked_time is null then 0 else tsa.worked_time end) as worked_time,
        sum(public.get_no_worked_time(tsa.id)) as no_worked_time,
        sum(case when tsa.worked_time is not null and tsa.worked_time != 0 then 1 else 0 end) as worked_days,
        sum(case when tsa.worked_time is not null and tsa.worked_time = 0 and rca.worked_time != 0.0 then 1 else 0 end) as not_worked_days,
        sum(public.get_reclamation_time_to_pay(tsa.id)) as other_time_to_pay,
        sum(public.get_reclamation_amount_to_pay(tsa.id)) as other_amount_to_pay,
        sum(public.get_reclamation_time_to_discount(tsa.id)) as other_time_to_discount,
        sum(public.get_reclamation_amount_to_discount(tsa.id)) as other_amount_to_discount,    
        sum(public.get_interruption_time(tsa.id)) as interruptions,
        sum(public.get_saturday70_time(tsa.id)) as saturdays70,
        sum(public.get_resolution_time(tsa.id)) as resolution,
        sum(public.get_unp_min_time(tsa.id)) as unp_min,
        sum(public.get_unp_hours_time(tsa.id)) as unp_hours,
        sum(case when hr_ext_hour.hours_to_be_pay is null then 0 else hr_ext_hour.hours_to_be_pay end) as extra_hours,
        sum(public.get_nocturnal_hours8(tsa.id)) as nocturnal_hours8,
        sum(public.get_nocturnal_hours16(tsa.id)) as nocturnal_hours16,
        public.get_other_incidences($1, $2, tsa.employee_id, tsa.contract_id, public.get_active_payroll_movement(tsa.contract_id, tsa.employee_id, tsa.date), aaa.id)::varchar(128) as other_incidences,
        sum(public.get_lm_quantity_hour(tsa.date, tsa.employee_id)) as license,
        sum(public.get_cm_common_house_time(tsa.id)) as cm_common_house,
        sum(public.get_cm_prof_house_time(tsa.id)) as cm_prof_house,
        sum(public.get_cm_common_hospital_time(tsa.id)) as cm_common_hospital,
        sum(public.get_cm_prof_hospital_time(tsa.id)) as cm_prof_hospital,
        sum(public.get_certificate(tsa.id)) as certificate
    FROM
        public.df_hr_timesheet_attendance tsa
        INNER JOIN public.account_analytic_account aaa ON (aaa.id = tsa.account_id)
        INNER JOIN public.hr_employee hr_emp ON (tsa.employee_id = hr_emp.id)
        LEFT OUTER JOIN public.hr_contract hr_contr ON (hr_contr.id = tsa.contract_id)
        LEFT OUTER JOIN public.df_hr_payroll_movement hr_pm ON (hr_pm.id = public.get_active_payroll_movement(tsa.contract_id, tsa.employee_id, tsa.date)) 
        LEFT OUTER JOIN public.df_hr_classifier_payroll_movement_type hr_cpmt ON (hr_cpmt.id = hr_pm.type_id)
        LEFT OUTER JOIN public.df_hr_extra_hour hr_ext_hour ON (hr_ext_hour.date = tsa.date and hr_ext_hour.contract_id = tsa.contract_id)    
        LEFT OUTER JOIN resource_calendar_attendance rca on (tsa.shift_id = rca.id)    
      WHERE tsa.date between $1 and $2
      GROUP BY 
        tsa.employee_id,
        tsa.contract_id, 
        public.get_active_payroll_movement(tsa.contract_id, tsa.employee_id, tsa.date),
        public.get_other_incidences($1, $2, tsa.employee_id, tsa.contract_id, public.get_active_payroll_movement(tsa.contract_id, tsa.employee_id, tsa.date), aaa.id),
        aaa.id,
        hr_emp.full_name,
        hr_contr.method_pay,
        hr_contr.work_day_month,
        hr_contr.work_time_month,
        hr_contr.work_time_daily 
      ORDER BY tsa.employee_id, tsa.contract_id, public.get_active_payroll_movement(tsa.contract_id, tsa.employee_id, tsa.date);
$body$
LANGUAGE 'sql' VOLATILE RETURNS NULL ON NULL INPUT SECURITY INVOKER;"""

    calculate_prepayroll_vac="""CREATE OR REPLACE FUNCTION "public"."calculate_prepayroll" (_finicio date, _ffin date, out employee_id integer, out contract_id integer, out mov_id integer, out cc integer, out _employee_name varchar, out _method_pay varchar, out _work_time_daily integer, out work_days_cc integer, out work_days_contract integer, out percent_cc numeric, out work_day_month integer, out adj_days numeric, out work_days_adjust_cc numeric, out work_time_cc double precision, out work_time_month double precision, out time_day double precision, out worked_time numeric, out no_worked_time numeric, out worked_days bigint, out not_worked_days bigint, out other_time_to_pay numeric, out other_amount_to_pay numeric, out other_time_to_discount numeric, out other_amount_to_discount numeric, out interruptions numeric, out saturdays70 numeric, out resolution numeric, out unp_min numeric, out unp_hours numeric, out extra_hours double precision, out nocturnal_hours8 numeric, out nocturnal_hours16 numeric, out other_incidences varchar, out vacations numeric) RETURNS SETOF record AS
$body$
SELECT 
        tsa.employee_id,
        tsa.contract_id,
        public.get_active_payroll_movement(tsa.contract_id, tsa.employee_id, tsa.date) mov_id,
        aaa.id as cc,
        hr_emp.full_name,
        hr_contr.method_pay,
        hr_contr.work_time_daily::integer, 
        sum(case when rca.worked_time is not null and rca.worked_time != 0 then 1 else 0 end)::integer as work_days_cc,
        public.get_contract_workable_day(tsa.contract_id, $1, $2) as work_days_contract,    
        case when public.get_contract_workable_day(tsa.contract_id, $1, $2) = 0 then 0 else (sum(case when rca.worked_time is not null and rca.worked_time != 0 then 1 else 0 end)::numeric(8,4)/public.get_contract_workable_day(tsa.contract_id, $1, $2)::numeric(8,4))::numeric(8,4) end as percent_cc,
        case when hr_contr.method_pay = 'salaried' then hr_contr.work_day_month else 0 end as work_day_month,
        (case when hr_contr.method_pay = 'salaried' then hr_contr.work_day_month else 0 end - public.get_contract_workable_day(tsa.contract_id, $1, $2)) *  case when public.get_contract_workable_day(tsa.contract_id, $1, $2) = 0 then 0 else (sum(case when rca.worked_time is not null and rca.worked_time != 0 then 1 else 0 end)::numeric(8,4)/public.get_contract_workable_day(tsa.contract_id, $1, $2)::numeric(8,4))::numeric(8,4) end as adj_days,
        sum(case when rca.worked_time is not null and rca.worked_time != 0 then 1 else 0 end) + (case when hr_contr.method_pay = 'salaried' then hr_contr.work_day_month else 0 end - public.get_contract_workable_day(tsa.contract_id, $1, $2)) *  case when public.get_contract_workable_day(tsa.contract_id, $1, $2) = 0 then 0 else (sum(case when rca.worked_time is not null and rca.worked_time != 0 then 1 else 0 end)::numeric(8,4)/public.get_contract_workable_day(tsa.contract_id, $1, $2)::numeric(8,4))::numeric(8,4) end as work_days_adjust_cc,
        (sum(case when rca.worked_time is not null and rca.worked_time != 0 then 1 else 0 end) + (case when hr_contr.method_pay = 'salaried' then hr_contr.work_day_month else 0 end - public.get_contract_workable_day(tsa.contract_id, $1, $2)) *  case when public.get_contract_workable_day(tsa.contract_id, $1, $2) = 0 then 0 else (sum(case when rca.worked_time is not null and rca.worked_time != 0 then 1 else 0 end)::numeric(8,4)/public.get_contract_workable_day(tsa.contract_id, $1, $2)::numeric(8,4))::numeric(8,4) end) * case when hr_contr.method_pay = 'salaried' then hr_contr.work_time_month/hr_contr.work_day_month else 0 end as work_time_cc,    
        case when hr_contr.method_pay = 'salaried' then hr_contr.work_time_month else 0 end as work_time_month,
        case when hr_contr.method_pay = 'salaried' then hr_contr.work_time_month/hr_contr.work_day_month else 0 end time_day,
        sum(case when tsa.worked_time is null then 0 else tsa.worked_time end) as worked_time,
        sum(public.get_no_worked_time(tsa.id)) as no_worked_time,
        sum(case when tsa.worked_time is not null and tsa.worked_time != 0 then 1 else 0 end) as worked_days,
        sum(case when tsa.worked_time is not null and tsa.worked_time = 0 and rca.worked_time != 0.0 then 1 else 0 end) as not_worked_days,
        sum(public.get_reclamation_time_to_pay(tsa.id)) as other_time_to_pay,
        sum(public.get_reclamation_amount_to_pay(tsa.id)) as other_amount_to_pay,
        sum(public.get_reclamation_time_to_discount(tsa.id)) as other_time_to_discount,
        sum(public.get_reclamation_amount_to_discount(tsa.id)) as other_amount_to_discount,    
        sum(public.get_interruption_time(tsa.id)) as interruptions,
        sum(public.get_saturday70_time(tsa.id)) as saturdays70,               
        sum(public.get_resolution_time(tsa.id)) as resolution,
        sum(public.get_unp_min_time(tsa.id)) as unp_min,
        sum(public.get_unp_hours_time(tsa.id)) as unp_hours,
        sum(case when hr_ext_hour.hours_to_be_pay is null then 0 else hr_ext_hour.hours_to_be_pay end) as extra_hours,
        sum(public.get_nocturnal_hours8(tsa.id)) as nocturnal_hours8,
        sum(public.get_nocturnal_hours16(tsa.id)) as nocturnal_hours16,
        public.get_other_incidences($1, $2, tsa.employee_id, tsa.contract_id, public.get_active_payroll_movement(tsa.contract_id, tsa.employee_id, tsa.date), aaa.id)::varchar(128) as other_incidences,
        sum(case when hr_hol_req.state = 'validate' and tsa.incidences != 'No contratado' then hr_hol_req.business_days else 0 end) as vacations        
    FROM
        public.df_hr_timesheet_attendance tsa
        INNER JOIN public.account_analytic_account aaa ON (aaa.id = tsa.account_id)
        INNER JOIN public.hr_employee hr_emp ON (tsa.employee_id = hr_emp.id)
        LEFT OUTER JOIN public.hr_contract hr_contr ON (hr_contr.id = tsa.contract_id)
        LEFT OUTER JOIN public.df_hr_payroll_movement hr_pm ON (hr_pm.id = public.get_active_payroll_movement(tsa.contract_id, tsa.employee_id, tsa.date)) 
        LEFT OUTER JOIN public.df_hr_classifier_payroll_movement_type hr_cpmt ON (hr_cpmt.id = hr_pm.type_id)
        LEFT OUTER JOIN public.df_hr_holidays_vacation_request hr_hol_req ON (hr_hol_req.reporting_date = tsa.date and hr_hol_req.employee_id = tsa.employee_id)
        LEFT OUTER JOIN public.df_hr_extra_hour hr_ext_hour ON (hr_ext_hour.date = tsa.date and hr_ext_hour.contract_id = tsa.contract_id)    
        LEFT OUTER JOIN resource_calendar_attendance rca on (tsa.shift_id = rca.id)    
      WHERE tsa.date between $1 and $2
      GROUP BY 
        tsa.employee_id,
        tsa.contract_id, 
        public.get_active_payroll_movement(tsa.contract_id, tsa.employee_id, tsa.date),
        public.get_other_incidences($1, $2, tsa.employee_id, tsa.contract_id, public.get_active_payroll_movement(tsa.contract_id, tsa.employee_id, tsa.date), aaa.id),
        aaa.id,
        hr_emp.full_name,
        hr_contr.method_pay,
        hr_contr.work_day_month,
        hr_contr.work_time_month,
        hr_contr.work_time_daily 
      ORDER BY tsa.employee_id, tsa.contract_id, public.get_active_payroll_movement(tsa.contract_id, tsa.employee_id, tsa.date);
$body$
LANGUAGE 'sql' VOLATILE RETURNS NULL ON NULL INPUT SECURITY INVOKER;"""

    calculate_prepayroll1="""CREATE OR REPLACE FUNCTION "public"."calculate_prepayroll" (_finicio date, _ffin date, out employee_id integer, out contract_id integer, out mov_id integer, out cc integer, out _employee_name varchar, out _method_pay varchar, out _work_time_daily integer, out work_days_cc integer, out work_days_contract integer, out percent_cc numeric, out work_day_month integer, out adj_days numeric, out work_days_adjust_cc numeric, out work_time_cc double precision, out work_time_month double precision, out time_day double precision, out worked_time numeric, out no_worked_time numeric, out worked_days bigint, out not_worked_days bigint, out other_time_to_pay numeric, out other_amount_to_pay numeric, out other_time_to_discount numeric, out other_amount_to_discount numeric, out interruptions numeric, out saturdays70 numeric, out resolution numeric, out unp_min numeric, out unp_hours numeric, out extra_hours double precision, out nocturnal_hours8 numeric, out nocturnal_hours16 numeric, out other_incidences varchar) RETURNS SETOF record AS
$body$
SELECT 
        tsa.employee_id,
        tsa.contract_id,
        public.get_active_payroll_movement(tsa.contract_id, tsa.employee_id, tsa.date) mov_id,
        aaa.id as cc,
        hr_emp.full_name,
        hr_contr.method_pay,
        hr_contr.work_time_daily::integer, 
        sum(case when rca.worked_time is not null and rca.worked_time != 0 then 1 else 0 end)::integer as work_days_cc,
        public.get_contract_workable_day(tsa.contract_id, $1, $2) as work_days_contract,    
        case when public.get_contract_workable_day(tsa.contract_id, $1, $2) = 0 then 0 else (sum(case when rca.worked_time is not null and rca.worked_time != 0 then 1 else 0 end)::numeric(8,4)/public.get_contract_workable_day(tsa.contract_id, $1, $2)::numeric(8,4))::numeric(8,4) end as percent_cc,
        case when hr_contr.method_pay = 'salaried' then hr_contr.work_day_month else 0 end as work_day_month,
        (case when hr_contr.method_pay = 'salaried' then hr_contr.work_day_month else 0 end - public.get_contract_workable_day(tsa.contract_id, $1, $2)) *  case when public.get_contract_workable_day(tsa.contract_id, $1, $2) = 0 then 0 else (sum(case when rca.worked_time is not null and rca.worked_time != 0 then 1 else 0 end)::numeric(8,4)/public.get_contract_workable_day(tsa.contract_id, $1, $2)::numeric(8,4))::numeric(8,4) end as adj_days,
        sum(case when rca.worked_time is not null and rca.worked_time != 0 then 1 else 0 end) + (case when hr_contr.method_pay = 'salaried' then hr_contr.work_day_month else 0 end - public.get_contract_workable_day(tsa.contract_id, $1, $2)) *  case when public.get_contract_workable_day(tsa.contract_id, $1, $2) = 0 then 0 else (sum(case when rca.worked_time is not null and rca.worked_time != 0 then 1 else 0 end)::numeric(8,4)/public.get_contract_workable_day(tsa.contract_id, $1, $2)::numeric(8,4))::numeric(8,4) end as work_days_adjust_cc,
        (sum(case when rca.worked_time is not null and rca.worked_time != 0 then 1 else 0 end) + (case when hr_contr.method_pay = 'salaried' then hr_contr.work_day_month else 0 end - public.get_contract_workable_day(tsa.contract_id, $1, $2)) *  case when public.get_contract_workable_day(tsa.contract_id, $1, $2) = 0 then 0 else (sum(case when rca.worked_time is not null and rca.worked_time != 0 then 1 else 0 end)::numeric(8,4)/public.get_contract_workable_day(tsa.contract_id, $1, $2)::numeric(8,4))::numeric(8,4) end) * case when hr_contr.method_pay = 'salaried' then hr_contr.work_time_month/hr_contr.work_day_month else 0 end as work_time_cc,    
        case when hr_contr.method_pay = 'salaried' then hr_contr.work_time_month else 0 end as work_time_month,
        case when hr_contr.method_pay = 'salaried' then hr_contr.work_time_month/hr_contr.work_day_month else 0 end time_day,
        sum(case when tsa.worked_time is null then 0 else tsa.worked_time end) as worked_time,
        sum(public.get_no_worked_time(tsa.id)) as no_worked_time,
        sum(case when tsa.worked_time is not null and tsa.worked_time != 0 then 1 else 0 end) as worked_days,
        sum(case when tsa.worked_time is not null and tsa.worked_time = 0 and rca.worked_time != 0.0 then 1 else 0 end) as not_worked_days,
        sum(public.get_reclamation_time_to_pay(tsa.id)) as other_time_to_pay,
        sum(public.get_reclamation_amount_to_pay(tsa.id)) as other_amount_to_pay,
        sum(public.get_reclamation_time_to_discount(tsa.id)) as other_time_to_discount,
        sum(public.get_reclamation_amount_to_discount(tsa.id)) as other_amount_to_discount,    
        sum(public.get_interruption_time(tsa.id)) as interruptions,
        sum(public.get_saturday70_time(tsa.id)) as saturdays70, 
        sum(public.get_resolution_time(tsa.id)) as resolution,
        sum(public.get_unp_min_time(tsa.id)) as unp_min,
        sum(public.get_unp_hours_time(tsa.id)) as unp_hours,
        sum(case when hr_ext_hour.hours_to_be_pay is null then 0 else hr_ext_hour.hours_to_be_pay end) as extra_hours,
        sum(public.get_nocturnal_hours8(tsa.id)) as nocturnal_hours8,
        sum(public.get_nocturnal_hours16(tsa.id)) as nocturnal_hours16,
        public.get_other_incidences($1, $2, tsa.employee_id, tsa.contract_id, public.get_active_payroll_movement(tsa.contract_id, tsa.employee_id, tsa.date), aaa.id)::varchar(128) as other_incidences        
    FROM
        public.df_hr_timesheet_attendance tsa
        INNER JOIN public.account_analytic_account aaa ON (aaa.id = tsa.account_id)
        INNER JOIN public.hr_employee hr_emp ON (tsa.employee_id = hr_emp.id)
        LEFT OUTER JOIN public.hr_contract hr_contr ON (hr_contr.id = tsa.contract_id)
        LEFT OUTER JOIN public.df_hr_payroll_movement hr_pm ON (hr_pm.id = public.get_active_payroll_movement(tsa.contract_id, tsa.employee_id, tsa.date)) 
        LEFT OUTER JOIN public.df_hr_classifier_payroll_movement_type hr_cpmt ON (hr_cpmt.id = hr_pm.type_id)        
        LEFT OUTER JOIN public.df_hr_extra_hour hr_ext_hour ON (hr_ext_hour.date = tsa.date and hr_ext_hour.contract_id = tsa.contract_id)    
        LEFT OUTER JOIN resource_calendar_attendance rca on (tsa.shift_id = rca.id)    
      WHERE tsa.date between $1 and $2
      GROUP BY 
        tsa.employee_id,
        tsa.contract_id, 
        public.get_active_payroll_movement(tsa.contract_id, tsa.employee_id, tsa.date),
        public.get_other_incidences($1, $2, tsa.employee_id, tsa.contract_id, public.get_active_payroll_movement(tsa.contract_id, tsa.employee_id, tsa.date), aaa.id),
        aaa.id,
        hr_emp.full_name,
        hr_contr.method_pay,
        hr_contr.work_day_month,
        hr_contr.work_time_month,
        hr_contr.work_time_daily 
      ORDER BY tsa.employee_id, tsa.contract_id, public.get_active_payroll_movement(tsa.contract_id, tsa.employee_id, tsa.date);
$body$
LANGUAGE 'sql' VOLATILE RETURNS NULL ON NULL INPUT SECURITY INVOKER;"""

    account_amount="""CREATE OR REPLACE FUNCTION "public"."account_amount" (_finicio date, _ffin date, out employee_id integer, out contract_id integer, out mov_id integer, out cc integer) RETURNS SETOF record AS
$body$
SELECT 
      tsa.employee_id, 
      tsa.contract_id, 
      public.get_active_payroll_movement(tsa.contract_id, tsa.employee_id, tsa.date) mov_id, 
      aaa.id as cc 
    FROM 
      public.account_analytic_account aaa 
      INNER JOIN public.df_hr_timesheet_attendance tsa ON (aaa.id = tsa.account_id) 
      INNER JOIN public.hr_employee hr_emp ON (tsa.employee_id = hr_emp.id)
      LEFT OUTER JOIN public.hr_contract hr_contr ON (hr_contr.id = tsa.contract_id)
      LEFT OUTER JOIN public.df_hr_payroll_movement hr_pm ON (hr_pm.id = public.get_active_payroll_movement(tsa.contract_id, tsa.employee_id, tsa.date)) 
      LEFT OUTER JOIN public.df_hr_classifier_payroll_movement_type hr_cpmt ON (hr_cpmt.id = hr_pm.type_id)
    WHERE tsa.date between $1 and $2
      and coalesce(hr_cpmt.name, '') != 'Baja' 
      and public.get_active_payroll_movement(tsa.contract_id, tsa.employee_id, tsa.date) is not null
    GROUP BY 
      tsa.employee_id, 
      tsa.contract_id, 
      public.get_active_payroll_movement(tsa.contract_id, tsa.employee_id, tsa.date), 
      aaa.id 
    ORDER BY tsa.employee_id, 
        tsa.contract_id, 
      public.get_active_payroll_movement(tsa.contract_id, tsa.employee_id, tsa.date)
$body$
LANGUAGE 'sql' VOLATILE RETURNS NULL ON NULL INPUT SECURITY INVOKER;"""

    
df_hr_prepayroll_installer()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
