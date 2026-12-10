import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature

# Plot just the basemap (no filled colors / no data)
fig = plt.figure(figsize=(12, 6))
ax = plt.axes(projection=ccrs.PlateCarree())
ax.set_global()
ax.spines['geo'].set_linewidth(2)

ax.coastlines(linewidth=1.5)
#ax.add_feature(cfeature.BORDERS, linestyle=':')

#plt.title("Global Map (Basemap Only)")
plt.savefig("C:\\Users\\covel\\OneDrive\\Desktop\\Dominic Diesel Dac\\Final Version Pre Submission Figures\\Figure 2\\2x blank cartopy map.png", dpi=900, bbox_inches='tight')
plt.show()


'''
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature

fig = plt.figure(figsize=(12,6))
ax = plt.axes(projection=ccrs.PlateCarree())
ax.set_global()
ax.spines['geo'].set_linewidth(2)
# Coastlines and borders
ax.coastlines()
ax.add_feature(cfeature.BORDERS, linestyle=':')

# Latitude / longitude gridlines
gl = ax.gridlines(
    draw_labels=True,
    linewidth=1,
    color='gray',
    alpha=0.5,
    linestyle='--'
)

gl.top_labels = False
gl.right_labels = False

#plt.savefig("C:\\Users\\covel\\OneDrive\\Desktop\\Dominic Diesel Dac\\Final Version Pre Submission Figures\\Figure 2\\lat lon cartopy map.png", dpi=900, bbox_inches='tight')
plt.show()
'''