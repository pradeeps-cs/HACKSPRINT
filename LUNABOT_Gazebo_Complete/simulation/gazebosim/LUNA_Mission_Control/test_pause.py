"""Mock supervisor tick; a stalled simulation clock must not issue motion."""
import test_supervisor
import mission_node as mod
import time
n=object.__new__(mod.Mission)
now=time.monotonic()
n.sim=10.;n.prev_sim=10.;n.speed_future=None;n.stopped=False
n.graph_check_at=now;n.graph_conflict='';n.last_progress_wall=now-2.;n.last_clock_wall=now-2.;n.heartbeat=now
n.goal=(-35.,-28.);n.region_phase='IDLE';n.stage='IDLE';n.feed=0.;n.feed_cmd=0.;n.manual=(.25,0.);n.manual_at=now;n.rotating=True;n.clock_paused=False
sent=[];dr=[];n.send=lambda *a:sent.append(a or (0.,0.));n.drill=lambda *a:dr.append(a)
n.tick()
assert n.clock_paused and n.goal==(-35.,-28.) and sent[-1]==(0.,0.) and dr[-1]==(0.,0.) and n.manual==(0.,0.)
print('Mock pause test passed: zero motion, zero spindle, route retained.')
