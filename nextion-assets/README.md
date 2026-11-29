# Nextion NX8048K050_011 Asset Pack

All assets in this folder are prepared for the 800x480 Nextion Enhanced
display. The original web images remain unchanged in `static/`.

## Import order

Import files into Nextion Editor in this order so picture IDs stay organized:

1. `branding/main-menu-background.jpg`
2. `branding/memphis-background.jpg`
3. All six files in `menu/`, in numeric order
4. All seven files in `detail/`, in numeric order
5. Both files in `transition/`, in numeric order

Use `main-menu-background.jpg` as the complete background of the `menu` page.
It already contains the logo with no surrounding rectangle. Do not place a
separate logo Picture component over it. `right-hand-logo.png` is retained as a
transparent master, but Nextion picture components do not reliably display PNG
alpha transparency.

## Pages

Create the project for **Enhanced / NX8048K050_011 / 800x480**.

Recommended pages:

| Page | Purpose |
|---|---|
| `menu` | Six fixed cocktail buttons in a 2-column, 3-row grid |
| `elderflower` | Elderflower Granita detail |
| `sugarcane` | Sugarcane & Rum detail |
| `oscar` | Oscar Juice detail |
| `verbana` | Honey Lemon Verbana detail, including Flubber button |
| `coppa` | Coppa Del Nonno detail |
| `monkey` | Operation Space Monkey detail |
| `flubber` | Hidden Add Flubber Friend detail |
| `tvfx` | Optional brief TV-static transition |

## Image sizes

- `menu/*.jpg`: 380x116 pixels
- `detail/*.jpg`: 800x480 pixels
- `branding/main-menu-background.jpg`: 800x480 pixels, with embedded logo
- `branding/memphis-background.jpg`: 800x480 pixels, without logo
- `branding/right-hand-logo.png`: fits within 300x72 pixels
- `transition/*.jpg`: 800x480 pixels

The complete pack is intentionally small enough for the display. Cocktail
names, prices, descriptions, buttons, borders, and color blocks should be
created as native Nextion components rather than baked into the photos. This
keeps the text sharp and makes the `.HMI` project easier to edit.

## Fixed menu order

1. Elderflower Granita — $22.00
2. Sugarcane & Rum — $18.00
3. Oscar Juice — $17.00
4. Honey Lemon Verbana — $19.99
5. Coppa Del Nonno — $24.00
6. Operation Space Monkey — $20.00

Add Flubber Friend is not placed on the main menu. It is opened only from the
Honey Lemon Verbana page.

## Ready-made main menu

The `main-menu/` directory contains a fully composed menu that does not require
any Nextion text or font components:

- `main-menu-complete.jpg`: use as the 800x480 `menu` page background
- `*-normal.jpg`: normal picture for an image-mode Button
- `*-pressed.jpg`: pressed picture for the same Button

Create six image-mode Button components with empty text. Use the normal image
as `pic` and the matching pressed image as `pic2`:

| Button | x | y | w | h | Release event |
|---|---:|---:|---:|---:|---|
| Elderflower | 10 | 76 | 252 | 190 | `page elderflower` |
| Sugarcane | 274 | 76 | 252 | 190 | `page sugarcane` |
| Oscar | 538 | 76 | 252 | 190 | `page oscar` |
| Verbana | 10 | 278 | 252 | 190 | `page verbana` |
| Coppa | 274 | 278 | 252 | 190 | `page coppa` |
| Monkey | 538 | 278 | 252 | 190 | `page monkey` |

All card text and prices are baked into the images. No Nextion fonts are needed
for this page.

## Ready-made detail pages

The `detail-pages/` directory contains seven complete 800x480 backgrounds:

| Nextion page | Background image |
|---|---|
| `elderflower` | `01-elderflower-granita-page.jpg` |
| `sugarcane` | `02-sugarcane-rum-page.jpg` |
| `oscar` | `03-oscar-juice-page.jpg` |
| `verbana` | `04-honey-lemon-verbana-page.jpg` |
| `coppa` | `05-coppa-del-nonno-page.jpg` |
| `monkey` | `06-operation-space-monkey-page.jpg` |
| `flubber` | `07-flubber-friend-page.jpg` |

Every page already includes its title, price, full description, panel, and
button artwork. No Nextion fonts or text components are required.

Place these image-mode buttons over the baked controls:

### Back button on every detail page

- Position: `x=18, y=13, w=112, h=40`
- Normal: `buttons/back-normal.jpg`
- Pressed: `buttons/back-pressed.jpg`
- Touch Release Event: `page menu`

### Back to Menu button on every detail page

- Position: `x=55, y=402, w=154, h=38`
- Normal: `buttons/menu-normal.jpg`
- Pressed: `buttons/menu-pressed.jpg`
- Touch Release Event: `page menu`

### Add Flubber button on `verbana` only

- Position: `x=222, y=402, w=178, h=38`
- Normal: `buttons/flubber-normal.jpg`
- Pressed: `buttons/flubber-pressed.jpg`
- Touch Release Event: `page flubber`

## Native old-TV transition

Nextion Enhanced cannot play the website GIF directly. The
`transition-native/` directory contains eight 800x480 frames that reproduce the
effect: static, tracking interference, vertical collapse, bright line, dot, and
black screen.

Create a page named `tvfx` containing:

- Picture component `p0`: `x=0, y=0, w=800, h=480`
- Timer component `tm0`: `tim=65`, `en=1`

Import `tv-01.jpg` through `tv-08.jpg` in order. Record their Picture IDs.

In the `tvfx` page **Preinitialize Event**:

```text
sys1=0
```

In its **Postinitialize Event**:

```text
tm0.en=1
```

Use this Timer Event, replacing `TV1` through `TV8` with the numeric Picture
IDs shown by Nextion Editor:

```text
sys1=sys1+1
if(sys1==1)
{
  p0.pic=TV1
}
if(sys1==2)
{
  p0.pic=TV2
}
if(sys1==3)
{
  p0.pic=TV3
}
if(sys1==4)
{
  p0.pic=TV4
}
if(sys1==5)
{
  p0.pic=TV5
}
if(sys1==6)
{
  p0.pic=TV6
}
if(sys1==7)
{
  p0.pic=TV7
}
if(sys1==8)
{
  p0.pic=TV8
  tm0.en=0
  if(sys0==0)
  {
    page menu
  }
  if(sys0==1)
  {
    page elderflower
  }
  if(sys0==2)
  {
    page sugarcane
  }
  if(sys0==3)
  {
    page oscar
  }
  if(sys0==4)
  {
    page verbana
  }
  if(sys0==5)
  {
    page coppa
  }
  if(sys0==6)
  {
    page monkey
  }
  if(sys0==7)
  {
    page flubber
  }
}
```

Change the six menu Button release events to:

```text
sys0=1
page tvfx
```

Use target `1` for Elderflower, `2` Sugarcane, `3` Oscar, `4` Verbana, `5`
Coppa, and `6` Monkey. Use target `7` on Add Flubber. On every Back/Menu
button use:

```text
sys0=0
page tvfx
```

At 65 milliseconds per frame the complete transition lasts approximately 0.52
seconds.
