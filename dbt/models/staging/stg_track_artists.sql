with stg_track_artists as (
    select *
    from {{ source('raw', 'tracks') }}
),

artist_lists as (
    select
        id as track_id,
        regexp_extract_all(id_artists, '[A-Za-z0-9]{22}') as artist_ids
    from stg_track_artists
    where id is not null
),

exploded as (
    select
        track_id,
        unnest(artist_ids) as artist_id,
        generate_subscripts(artist_ids, 1) as artist_position
    from artist_lists
)

select
    track_id,
    artist_id,
    min(artist_position) as artist_position
from exploded
group by track_id, artist_id
