<?php
/** Basic SEO output. Steps aside when Rank Math or Yoast is active. */
if ( ! defined( 'ABSPATH' ) ) { exit; }

function pit_has_seo_plugin() { return defined( 'RANK_MATH_VERSION' ) || defined( 'WPSEO_VERSION' ); }

add_filter( 'pre_get_document_title', function ( $title ) {
	if ( pit_has_seo_plugin() || ! is_page() ) { return $title; }
	$own = get_post_meta( get_queried_object_id(), '_pit_title', true );
	return $own ? $own : $title;
} );

add_action( 'wp_head', function () {
	if ( pit_has_seo_plugin() || ! is_page() ) { return; }
	$id   = get_queried_object_id();
	$desc = get_post_meta( $id, '_pit_desc', true );
	$url  = wp_get_canonical_url( $id );
	if ( $desc ) {
		echo '<meta name="description" content="' . esc_attr( $desc ) . '">' . "\n";
		echo '<meta property="og:description" content="' . esc_attr( $desc ) . '">' . "\n";
	}
	echo '<meta property="og:type" content="website"><meta property="og:title" content="' . esc_attr( wp_get_document_title() ) . '"><meta property="og:url" content="' . esc_url( $url ) . '">' . "\n";
	echo '<meta property="og:image" content="' . esc_url( get_template_directory_uri() . '/assets/img/photo-industrial-steel-frame.jpg' ) . '">' . "\n";
	if ( is_front_page() ) {
		$data = array( '@context' => 'https://schema.org', '@type' => 'Organization', 'name' => get_bloginfo( 'name' ), 'url' => home_url( '/' ), 'areaServed' => 'United States', 'description' => $desc );
		echo '<script type="application/ld+json">' . wp_json_encode( $data ) . '</script>' . "\n";
	}
} );
