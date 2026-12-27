"""Gami-only adapter for the existing layered village scenery."""
def paint(daily,c,sc,t,period,weather):
    env=sc['env'];variant=sc.get('_variant',0)
    if env in daily.nature.OUTDOOR or env=='hut_inside':
        import village_vector
        village_vector.render(c,env,variant,period,t,weather)
    else:
        # Original market and poor-house architecture, not the rough prototype.
        c.set_source_surface(daily.background(env,variant,period));c.paint()
    daily.nature.motion(c,env,t,period,weather)
