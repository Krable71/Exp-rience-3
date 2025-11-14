import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, CheckButtons
import climlab



# Charger NCEP
num_lev = 30
ncep_T = np.load('ncep_T.npy') + 273.15
ncep_lev = np.load('ncep_lev.npy')



# Création modèle 1D
def create_model(albedo=0.25, co2_factor=1.0, adj_lapse_rate=6.5): # Vous pouvez ajouter les autres gaz en suivant la même méthode que le CO2
    state = climlab.column_state(num_lev=num_lev)
    h2o = climlab.radiation.ManabeWaterVapor(name='WaterVapor', state=state)
    rad = climlab.radiation.RRTMG(name='Radiation', state=state, specific_humidity=h2o.q, albedo=albedo)
    conv = climlab.convection.ConvectiveAdjustment(name='Convection', state=state, adj_lapse_rate=adj_lapse_rate)
    rcm = climlab.couple([conv, rad, h2o])
    rcm.absorber_vmr['CO2'] *= co2_factor
    return rcm

# Création fenêtre et axes
fig, ax = plt.subplots(figsize=(7,6))
plt.subplots_adjust(left=0.25, bottom=0.4)

# Profil initial
rcm = create_model()
rcm.integrate_years(1) # Simulé sur 1 an pour accélérer la mise à jour.
line_model, = ax.plot(rcm.Tatm[::-1], rcm.lev[::-1], color='red', lw=2, label='Modèle 1D')
point_surface, = ax.plot([rcm.Ts.item()], [1000], 'bo', label='Surface')


# NCEP
line_ncep, = ax.plot(ncep_T, ncep_lev, 'g--', lw=2, label='NCEP/NCAR')


ax.set_xlabel('Température (K)')
ax.set_ylabel('Pression (hPa)')
ax.invert_yaxis()
ax.grid(True)
ax.legend()
ax.set_title('Profil vertical interactif')

# Sliders
axcolor = 'lightgoldenrodyellow'

# Permet de positionner les sliders sur le graphique.
ax_co2 = plt.axes([0.25, 0.30, 0.65, 0.03], facecolor=axcolor)
ax_alb = plt.axes([0.25, 0.25, 0.65, 0.03], facecolor=axcolor)
ax_lr = plt.axes([0.25, 0.20, 0.65, 0.03], facecolor=axcolor)

# Ces valeurs permettent d'ajuster les sliders pour les valeurs voulues.
s_co2 = Slider(ax_co2, 'CO2×', 0.5, 10.0, valinit=1.0, valstep=0.5)
s_alb = Slider(ax_alb, 'Albédo', 0.1, 1.0, valinit=0.25, valstep=0.1)
s_lr = Slider(ax_lr, 'Γ °C/km', 0.0, 10.0, valinit=6.5, valstep=0.5)

# Checkbox NCEP
rax = plt.axes([0.025, 0.4, 0.15, 0.15],)
check = CheckButtons(rax, ['Afficher NCEP'])

def update_checkbox(label):
    line_ncep.set_visible(check.get_status()[0])
    fig.canvas.draw_idle()
check.on_clicked(update_checkbox)

# Fonction de mise à jour du graphique. Ajouter les autres gaz de la même manière que le CO2
def update(val):
    co2 = s_co2.val
    alb = s_alb.val
    lr = s_lr.val
    rcm = create_model(albedo=alb, co2_factor=co2, adj_lapse_rate=lr)
    rcm.integrate_years(1)
    line_model.set_xdata(rcm.Tatm[::-1])
    line_model.set_ydata(rcm.lev[::-1])
    point_surface.set_xdata([rcm.Ts.item()])
    point_surface.set_ydata([1000])
    ax.set_title(f'CO2={co2}×, Albédo={alb:.2f}, Γ={lr:.1f} °C/km')
    fig.canvas.draw_idle()


# Utilise la mise à jour sur les valeurs de chaque sliders
s_co2.on_changed(update)
s_alb.on_changed(update)
s_lr.on_changed(update)

plt.show()
