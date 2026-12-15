<?php
/** Project case studies: Projects > Add New in wp-admin. */
if ( ! defined( 'ABSPATH' ) ) { exit; }

function pit_sectors() {
	return array( 'industrial' => 'Industrial', 'commercial' => 'Commercial', 'manufacturing' => 'Manufacturing', 'warehouses' => 'Warehouses', 'platforms' => 'Platforms & Structures' );
}
function pit_project_fields() {
	return array( '_pit_location' => 'Location (only if approved)', '_pit_software' => 'Software used', '_pit_scope' => 'Scope of detailing', '_pit_requirements' => 'Project requirements', '_pit_deliverables' => 'Deliverables' );
}

add_action( 'init', function () {
	register_post_type( 'pit_project', array(
		'labels'       => array( 'name' => 'Projects', 'singular_name' => 'Project', 'add_new_item' => 'Add New Project' ),
		'public'       => true,
		'show_in_rest' => true,
		'menu_icon'    => 'dashicons-building',
		'supports'     => array( 'title', 'editor', 'thumbnail', 'excerpt' ),
		'rewrite'      => array( 'slug' => 'projects', 'with_front' => false ),
		'has_archive'  => false,
	) );
	register_taxonomy( 'pit_sector', 'pit_project', array(
		'labels'             => array( 'name' => 'Project Types', 'singular_name' => 'Project Type' ),
		'hierarchical'       => true,
		'show_in_rest'       => true,
		'show_admin_column'  => true,
		'publicly_queryable' => false,
	) );
} );

add_action( 'add_meta_boxes_pit_project', function () {
	add_meta_box( 'pit_project_info', 'Project details (publish only client-approved information)', function ( $post ) {
		wp_nonce_field( 'pit_project_save', 'pit_project_nonce' );
		foreach ( pit_project_fields() as $key => $label ) {
			echo '<p><label><strong>' . esc_html( $label ) . '</strong><br><textarea class="widefat" rows="2" name="' . esc_attr( $key ) . '">' . esc_textarea( get_post_meta( $post->ID, $key, true ) ) . '</textarea></label></p>';
		}
		echo '<p>Write the overview in the main editor and add approved screenshots and drawing samples there as a Gallery. Set a Featured Image for the card.</p>';
	}, 'pit_project', 'normal', 'high' );
} );

add_action( 'save_post_pit_project', function ( $id ) {
	if ( ! isset( $_POST['pit_project_nonce'] ) || ! wp_verify_nonce( sanitize_key( $_POST['pit_project_nonce'] ), 'pit_project_save' ) || ! current_user_can( 'edit_post', $id ) ) { return; }
	foreach ( array_keys( pit_project_fields() ) as $key ) {
		update_post_meta( $id, $key, sanitize_textarea_field( wp_unslash( isset( $_POST[ $key ] ) ? $_POST[ $key ] : '' ) ) );
	}
} );

add_shortcode( 'pit_projects', function ( $atts ) {
	$atts  = shortcode_atts( array( 'limit' => -1, 'filters' => 0 ), $atts );
	$posts = get_posts( array( 'post_type' => 'pit_project', 'numberposts' => (int) $atts['limit'], 'orderby' => 'menu_order date' ) );
	$out   = '';
	if ( $atts['filters'] ) {
		$out .= '<div class="pit-filters"><button type="button" data-filter="all" aria-pressed="true">All</button>';
		foreach ( pit_sectors() as $slug => $label ) { $out .= '<button type="button" data-filter="' . esc_attr( $slug ) . '" aria-pressed="false">' . esc_html( $label ) . '</button>'; }
		$out .= '</div>';
	}
	if ( ! $posts ) {
		$admin = current_user_can( 'edit_posts' ) ? '<p><a href="' . esc_url( admin_url( 'post-new.php?post_type=pit_project' ) ) . '">Administrator: add an approved case study</a></p>' : '';
		return $out . '<div class="pit-empty"><h3>Approved case studies will appear here</h3><p>We publish project work only with client permission. Contact us to discuss capabilities relevant to your project.</p>' . $admin . '</div>';
	}
	$out .= '<div class="pit-grid pit-cols-3">';
	foreach ( $posts as $post ) {
		$slugs = wp_get_post_terms( $post->ID, 'pit_sector', array( 'fields' => 'slugs' ) );
		$names = wp_get_post_terms( $post->ID, 'pit_sector', array( 'fields' => 'names' ) );
		$title = get_the_title( $post );
		$out  .= '<article class="pit-card pit-photo-card" data-sectors="' . esc_attr( implode( ' ', (array) $slugs ) ) . '">';
		if ( has_post_thumbnail( $post ) ) { $out .= '<figure class="pit-card-img">' . get_the_post_thumbnail( $post, 'medium_large', array( 'alt' => $title ) ) . '</figure>'; }
		$out .= '<div class="pit-card-body"><h3>' . esc_html( $title ) . '</h3><ul class="pit-meta">';
		if ( $names ) { $out .= '<li><strong>Type:</strong> ' . esc_html( implode( ', ', $names ) ) . '</li>'; }
		foreach ( array( '_pit_location' => 'Location', '_pit_software' => 'Software', '_pit_scope' => 'Scope', '_pit_deliverables' => 'Deliverables' ) as $key => $label ) {
			$v = get_post_meta( $post->ID, $key, true );
			if ( $v ) { $out .= '<li><strong>' . $label . ':</strong> ' . esc_html( $v ) . '</li>'; }
		}
		$out .= '</ul><p class="pit-more"><a href="' . esc_url( get_permalink( $post ) ) . '">View Project: ' . esc_html( $title ) . '</a></p></div></article>';
	}
	return $out . '</div><p class="pit-empty pit-none" hidden>No approved case studies in this category yet.</p>';
} );
