cd /workspace; mkdir -p bl; U=https://download.blender.org/release/Blender5.2/blender-5.2.3-linux-x64.tar.xz
Z=$(curl -sIL $U | grep -i content-length | tail -1 | tr -dc 0-9); P=$(( Z/16+1 )); echo "ukuran $Z"
for i in $(seq 0 15); do a=$((i*P)); b=$((a+P-1)); [ $b -ge $Z ] && b=$((Z-1)); (for k in 1 2 3 4; do curl -s --max-time 300 -r $a-$b -o bl/$(printf %02d $i) $U && [ $(stat -c%s bl/$(printf %02d $i)) = $((b-a+1)) ] && break; done) & done; wait
cat bl/?? > bl.tar.xz; echo "unduh $(stat -c%s bl.tar.xz) $(date +%T)"
curl -s https://download.blender.org/release/Blender5.2/blender-5.2.3.sha256 | grep linux-x64 | cut -d" " -f1; sha256sum bl.tar.xz | cut -d" " -f1
mkdir -p blx; python3 -c "import tarfile; tarfile.open('/workspace/bl.tar.xz').extractall('/workspace/blx')" && echo "BLENDER SIAP $(date +%T)"
