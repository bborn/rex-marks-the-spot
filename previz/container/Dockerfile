# Builds and runs Bloodshot and Bloodsynth on Linux, plus the denoiser.
FROM archlinux:latest
RUN pacman -Syu --noconfirm --needed base-devel clang clang20 lld shaderc rsync util-linux ffmpeg wayland libxcb libxkbcommon libxkbcommon-x11 fontconfig harfbuzz harfbuzz-icu freetype2 fribidi icu glu cairo libpng libexif zlib vulkan-icd-loader vulkan-headers vulkan-radeon vulkan-intel vulkan-swrast vulkan-tools noto-fonts ttf-dejavu ttf-liberation imagemagick git unzip curl jq libva libva-mesa-driver mesa python python-numpy openimagedenoise which time && pacman -Scc --noconfirm
RUN curl -fsSL -o /tmp/w.zip https://github.com/gfx-rs/wgpu-native/releases/download/v29.0.1.1/wgpu-linux-x86_64-release.zip && mkdir -p /opt/wgpu-29 && unzip -q /tmp/w.zip -d /opt/wgpu-29 && rm /tmp/w.zip \
 && cp -r /opt/wgpu-29/include/webgpu /usr/include/webgpu && cp /opt/wgpu-29/lib/libwgpu_native.* /usr/lib/ && ldconfig
