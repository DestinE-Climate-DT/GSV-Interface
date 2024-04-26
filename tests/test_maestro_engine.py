#!/usr/bin/env python

#
# simple maestro engine test, using an ad hoc FDB injector
#

import os
from multiprocessing import Process, Pipe
import subprocess
import yaml
import maestro_core as M
from gsv.retriever import GSVRetriever

# 
mstro_librarian_path = "" 
schema_path = "" 
workflow_name = "mstro_engine"
gsv_schema = "gsv.yaml"
fdb_request_schema ="fdb_request_schema.yaml" 
schema_list = gsv_schema + ";" + fdb_request_schema
librarian_cdo_archiver_ready="librarian_archiver_ready"
librarian_cdo_stager_ready="librarian_stager_ready"
max_wait = 360*1000*1000*1000
request_file = "gsvrequest_example.yaml"
g_cdo_table = {}
#


def pm(parent_conn, producer_conn, consumer_conn):
    print("[pm] started")
    M.mstro_init(workflow_name, "pm", 0)
    print("[pm] mstro init done")
    M.mstro_pm_start()
    print("[pm] pm start done")

    # tell the others about us:
    consumer_conn.send(M.mstro_pm_getinfo())
    producer_conn.send(M.mstro_pm_getinfo())
    print("[pm] sent pminfo")

    # wait for termination from runner script:
    termination_dummy = parent_conn.recv()
    print("[pm] received shutdown")

    M.mstro_pm_terminate()
    M.mstro_finalize();

def producer(pm_conn):  
    print("[producer] started")
    M.mstro_init(workflow_name, "producer", 0)
    print("[producer] mstro init done")
    pm_info = pm_conn.recv()
    pm_conn.close()
    M.mstro_pm_attach(pm_info)
    print("[producer] attached to PM")

    print("[producer] starting librarian job")
    os.environ['MSTRO_POOL_MANAGER_INFO'] = pm_info
    os.environ['MSTRO_COMPONENT_NAME'] = "Librarian producer"
    librarian_cmd = "MSTRO_SCHEMA_PATH=\"" +schema_path+ "\" MSTRO_SCHEMA_LIST=\"" + schema_list+ "\" " + mstro_librarian_path+"librarian --stage --layer FDB --access " +request_file+ " --archiver-ready-name " +librarian_cdo_archiver_ready+ " --stager-ready-name " +librarian_cdo_stager_ready
    print("[producer] librarian command: ", librarian_cmd)
    os.system(librarian_cmd);
    print("[producer] librarian job done");

    M.mstro_finalize();
    print("[producer] done");


def consumer(pm_conn):
    # Workflow connection
    print("[consumer] started")
    M.mstro_init(workflow_name, "consumer", 0)
    print("[consumer] mstro init done")
    pm_info = pm_conn.recv()
    pm_conn.close()
    M.mstro_pm_attach(pm_info)
    print("[consumer] attached to PM")
   
    # Event subscriptions
    cdo_predicate = "(has .maestro.core.cdo.name)"
    cdo_sel = M.mstro_cdo_selector_create(None, None, cdo_predicate)
    print("[consumer] selector created")
    cdo_sub = M.mstro_subscribe(cdo_sel, M.MSTRO_POOL_EVENT_OFFER, M.MSTRO_SUBSCRIPTION_OPTS_REQUIRE_ACK |    M.MSTRO_SUBSCRIPTION_OPTS_NO_LOCAL_EVENTS)
    print("[consumer] subscribed to cdo events")
    app_sub = M.mstro_subscribe(None, M.MSTRO_POOL_EVENT_APP_LEAVE, False)
    print("[consumer] subscribed to app events")
    
    # Workflow sync -- interlock
    archiver_cdo_ready = M.mstro_cdo_declare(librarian_cdo_archiver_ready, None)
    print("[consumer] cdo_archiver_ready declared")
    M.mstro_cdo_offer(archiver_cdo_ready)
    print("[consumer] cdo_archiver_ready offered")
    stager_cdo_ready = M.mstro_cdo_declare(librarian_cdo_stager_ready, None)
    M.mstro_cdo_require(stager_cdo_ready)
    M.mstro_cdo_demand(stager_cdo_ready)
    M.mstro_cdo_dispose(stager_cdo_ready)
    M.mstro_cdo_withdraw(archiver_cdo_ready)
    M.mstro_cdo_dispose(archiver_cdo_ready)
    print("[consumer] cdo_stager_ready demanded")
    print("[consumer] workflow sync done")
    
    # Poll events loop
    done = False
    starttime = M.mstro_clock()
    while not done:
        if M.mstro_clock() > (starttime+max_wait):
            print("Waited "+ max_wait/(1000*1000*1000) + "s and still not done")
            break
        
        if done == True:
            break
        
        #Poll app join/leave
        e = M.mstro_subscription_poll(app_sub)
        if e:
            for sub_e in e:
                if sub_e.kind == M.MSTRO_POOL_EVENT_APP_LEAVE :
                    print("[consumer] Noticed LEAVE event of app: ", sub_e.payload.leave.appid)
                    done = True
            continue
        #Poll cdo subscription
        e = M.mstro_subscription_poll(cdo_sub)
        if e:
            for sub_e in e:
                event_name = M.mstro_pool_event_description(sub_e.kind)
                if sub_e.kind == M.MSTRO_POOL_EVENT_OFFER :
                    cdo_name = sub_e.payload.offer.cdo_name
                    if cdo_name == librarian_cdo_stager_ready:
                        print("[consumer] seen stager ready cdo")
                        pass # it is enough to only know it has been offered
                    else:
                        print("[consumer] CDO event for: `" + cdo_name +"`")
                        #check if we have already seen the cdo
                        if cdo_name not in g_cdo_table.keys():
                            cdo_e = {}
                            cdo_e = M.mstro_cdo_declare(cdo_name, None)
                            g_cdo_table[cdo_name] = cdo_e                
                            # Reserving the CDO
                            M.mstro_cdo_require(cdo_e)
                            # [buffering use-case] demand the CDO
                            M.mstro_cdo_demand(cdo_e)
                            M.mstro_cdo_attributes_print(cdo_e)
        
            #Acknowledge all
            M.mstro_subscription_ack(cdo_sub, e)
            continue
    
    # Get reference data from the GSV FDB engine 
    with open(request_file) as f:
            master_request = yaml.safe_load(f)
            gsvrequest = master_request["GSVREQUEST"]
    gsv = GSVRetriever()
    data_fdb = gsv.request_data(request=gsvrequest, engine="fdb")
    print("[consumer] GSV data_fdb received")

    assert g_cdo_table != {}

    # [buffering use-case] Request data by handle and sanity check
    data_maestro = gsv.request_data(request=gsvrequest, engine="maestro", cdos=g_cdo_table.values())
    print("[consumer] GSV data_handle received")
    assert data_maestro.identical(data_fdb)
    print("[consumer] output is consistent")
    
    # Clean up
    for cdo_e in g_cdo_table.values():
        M.mstro_cdo_dispose(cdo_e)  
    print("[consumer] cleanup done")
       
    M.mstro_finalize();
    print("[consumer] done")

if __name__ == '__main__':
    mstro_librarian_path = os.getenv('MSTRO_LIBRARIAN_PATH')
    schema_path = mstro_librarian_path
    os.environ['MSTRO_WORKFLOW_NAME'] = workflow_name
    os.environ['MSTRO_SCHEMA_PATH'] = schema_path
    os.environ['MSTRO_SCHEMA_LIST'] = schema_list

    # Connector pipes
    pm_parent_conn, pm_child_conn = Pipe()
    producer_parent_conn, producer_child_conn = Pipe()
    consumer_parent_conn, consumer_child_conn = Pipe()
  
    # Start workers
    consumer_proc = Process(target=consumer, args=(consumer_child_conn,))
    producer_proc = Process(target=producer, args=(producer_child_conn,))
    print("starting consumer")
    consumer_proc.start()
    print("starting producer")
    producer_proc.start()

    # Start PM
    pm_proc = Process(target=pm, args=(pm_child_conn, producer_parent_conn, consumer_parent_conn,))
    print("starting PM")
    pm_proc.start()

    # Wait for workers to do their work and terminate
    consumer_proc.join()
    print("consumer joined")
    producer_proc.join()
    print("producer joined")
    
    # Tell PM to stop
    pm_parent_conn.send("Please terminate")
    pm_proc.join()
    print("pm joined")

    print("success")


