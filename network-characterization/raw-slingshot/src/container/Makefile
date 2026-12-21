.PHONY: all

TAG = 1.0

all: Containerfile
	buildah build \
		--layers \
		--squash \
		--tag cxi:$(TAG) \
		--file Containerfile