$srcDir = 'C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved'
$shots = @(
    'M7R2_M1911_Side','M7R2_M1911_TQ','M7R2_M1911_Back',
    'M7R2_Revolver_Side','M7R2_Revolver_TQ',
    'M7R2_Shotgun_Side','M7R2_Shotgun_TQ','M7R2_Shotgun_Back',
    'M7R2_Rifle_Side','M7R2_Rifle_TQ','M7R2_Rifle_Back'
)
foreach ($s in $shots) {
    & 'C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\Tools\CropM7Shot.ps1' -Src (Join-Path $srcDir ($s + '.png')) -Dst (Join-Path $srcDir ($s + '_crop.png')) -X 760 -Y 220 -W 420 -H 520
}
